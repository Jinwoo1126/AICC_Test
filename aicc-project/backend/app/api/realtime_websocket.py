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
            # 세션 설정
            session_config = {
                "type": "session.update",
                "session": {
                    "modalities": ["text", "audio"],
                    "instructions": """당신은 친절하고 전문적인 AI 상담원입니다.
사용자의 질문에 정확하고 도움이 되는 답변을 제공하세요.
필요한 경우 search_knowledge_base 함수를 사용하여 지식 베이스를 검색하세요.""",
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
                            "description": "지식 베이스에서 사용자 질문과 관련된 정보를 검색합니다.",
                            "parameters": {
                                "type": "object",
                                "properties": {
                                    "query": {
                                        "type": "string",
                                        "description": "검색할 쿼리 텍스트"
                                    }
                                },
                                "required": ["query"]
                            }
                        }
                    ],
                    "tool_choice": "auto",
                    "temperature": 0.8,
                    "max_response_output_tokens": 4096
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
