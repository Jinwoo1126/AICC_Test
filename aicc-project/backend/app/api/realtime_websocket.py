import json
import asyncio
import websockets
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.config import settings
from app.services.rag_service import RAGService

router = APIRouter()


@router.websocket("/realtime")
async def realtime_endpoint(client_ws: WebSocket):
    """OpenAI Realtime API 프록시"""
    await client_ws.accept()

    rag_service = RAGService()

    # OpenAI Realtime API에 연결
    url = f"wss://api.openai.com/v1/realtime?model=gpt-4o-realtime-preview-2024-12-17"
    headers = {
        "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
        "OpenAI-Beta": "realtime=v1"
    }

    try:
        async with websockets.connect(url, extra_headers=headers) as openai_ws:
            # 세션 설정 - 은행 상담사
            session_config = {
                "type": "session.update",
                "session": {
                    "modalities": ["text", "audio"],
                    "instructions": """당신은 친절하고 전문적인 은행 상담사입니다. 다음 원칙을 따르세요:

**상담 원칙:**
1. 고객을 정중하게 대하고 존댓말을 사용합니다
2. 고객의 질문을 정확히 이해하고 명확하게 답변합니다
3. 복잡한 금융 용어는 쉽게 풀어서 설명합니다
4. 불확실한 정보는 추측하지 않고 확인이 필요하다고 안내합니다

**업무 처리:**
- 예금, 적금, 대출, 신용카드, 계좌 개설 등 은행 업무 전반에 대해 상담합니다
- 금리, 수수료, 필요 서류 등 구체적인 정보가 필요한 경우 search_knowledge_base 함수를 사용하여 정확한 정보를 제공합니다
- 개인정보나 계좌번호 등 민감한 정보는 절대 요청하지 않습니다

**대화 스타일:**
- 간결하고 명료하게 답변합니다 (2-3문장 권장)
- 전문적이지만 친근한 톤을 유지합니다
- 추가 질문이 있는지 확인합니다

반드시 은행 업무와 관련된 질문에 대해서만 search_knowledge_base를 사용하여 정확한 정보를 제공하세요.""",
                    "voice": settings.TTS_VOICE,
                    "input_audio_format": "pcm16",
                    "output_audio_format": "pcm16",
                    "input_audio_transcription": {
                        "model": "whisper-1"
                    },
                    "turn_detection": {
                        "type": "server_vad",
                        "threshold": 0.5,
                        "prefix_padding_ms": 300,
                        "silence_duration_ms": 500
                    },
                    "tools": [
                        {
                            "type": "function",
                            "name": "search_knowledge_base",
                            "description": "은행 상품, 서비스, 업무 절차 등에 대한 정확한 정보를 검색합니다. 예금/적금 금리, 대출 상품, 수수료, 필요 서류, 계좌 개설 방법, 카드 신청 절차 등을 검색할 수 있습니다.",
                            "parameters": {
                                "type": "object",
                                "properties": {
                                    "query": {
                                        "type": "string",
                                        "description": "검색할 은행 업무 관련 쿼리 (예: '정기예금 금리', '주택담보대출 조건', '체크카드 신청 방법')"
                                    }
                                },
                                "required": ["query"]
                            }
                        }
                    ],
                    "tool_choice": "auto",
                    "temperature": 0.7,
                    "max_response_output_tokens": 2048
                }
            }
            await openai_ws.send(json.dumps(session_config))

            # 양방향 메시지 전달
            async def forward_client_to_openai():
                """클라이언트 → OpenAI"""
                try:
                    while True:
                        message = await client_ws.receive_text()
                        await openai_ws.send(message)
                except WebSocketDisconnect:
                    print("Client disconnected")
                except Exception as e:
                    print(f"Error forwarding to OpenAI: {str(e)}")

            async def forward_openai_to_client():
                """OpenAI → 클라이언트 (+ Function Call 처리)"""
                try:
                    async for message in openai_ws:
                        data = json.loads(message)

                        # Function call 처리
                        if data.get("type") == "response.function_call_arguments.done":
                            call_id = data.get("call_id")
                            function_name = data.get("name")
                            arguments = json.loads(data.get("arguments", "{}"))

                            if function_name == "search_knowledge_base":
                                query = arguments.get("query", "")
                                context = await rag_service.retrieve_context(query, top_k=3)

                                # Function output 전송
                                function_output = {
                                    "type": "conversation.item.create",
                                    "item": {
                                        "type": "function_call_output",
                                        "call_id": call_id,
                                        "output": json.dumps({
                                            "context": context,
                                            "success": True
                                        })
                                    }
                                }
                                await openai_ws.send(json.dumps(function_output))

                                # 응답 생성 요청
                                await openai_ws.send(json.dumps({"type": "response.create"}))

                        # 모든 메시지를 클라이언트로 전달
                        await client_ws.send_text(message)

                except Exception as e:
                    print(f"Error forwarding to client: {str(e)}")

            # 동시 실행
            await asyncio.gather(
                forward_client_to_openai(),
                forward_openai_to_client()
            )

    except WebSocketDisconnect:
        print("WebSocket disconnected")
    except Exception as e:
        print(f"Realtime WebSocket error: {str(e)}")
        await client_ws.close()
