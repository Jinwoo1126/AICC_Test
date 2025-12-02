import json
import base64
import asyncio
from typing import Optional, Callable
import httpx
from app.config import settings
from app.services.rag_service import RAGService


class RealtimeService:
    """OpenAI Realtime API를 사용한 실시간 음성 대화 서비스"""

    def __init__(self):
        self.api_key = settings.OPENAI_API_KEY
        self.model = "gpt-4o-realtime-preview-2024-12-17"
        self.rag_service = RAGService()
        self.ws = None
        self.client_ws = None

    async def connect(self):
        """OpenAI Realtime API에 연결"""
        url = f"wss://api.openai.com/v1/realtime?model={self.model}"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "OpenAI-Beta": "realtime=v1"
        }

        # httpx WebSocket 연결
        async with httpx.AsyncClient() as client:
            # WebSocket 연결은 직접 구현 필요
            pass

    async def handle_client_message(self, client_ws, openai_ws):
        """클라이언트로부터 메시지 수신 및 OpenAI로 전달"""
        try:
            async for message in client_ws.iter_text():
                data = json.loads(message)

                # 클라이언트 메시지를 OpenAI로 전달
                if data.get("type") == "input_audio_buffer.append":
                    await openai_ws.send_text(json.dumps(data))
                elif data.get("type") == "input_audio_buffer.commit":
                    await openai_ws.send_text(json.dumps(data))
                elif data.get("type") == "response.create":
                    await openai_ws.send_text(json.dumps(data))

        except Exception as e:
            print(f"Client message handling error: {str(e)}")

    async def handle_openai_message(self, client_ws, openai_ws):
        """OpenAI로부터 메시지 수신 및 클라이언트로 전달"""
        try:
            async for message in openai_ws.iter_text():
                data = json.loads(message)

                # OpenAI 응답을 클라이언트로 전달
                await client_ws.send_text(message)

                # Function calling 처리
                if data.get("type") == "response.function_call_arguments.done":
                    await self.handle_function_call(data, openai_ws)

        except Exception as e:
            print(f"OpenAI message handling error: {str(e)}")

    async def handle_function_call(self, data, openai_ws):
        """Function call 처리 (RAG 검색)"""
        try:
            function_name = data.get("name")
            arguments = json.loads(data.get("arguments", "{}"))

            if function_name == "search_knowledge_base":
                query = arguments.get("query", "")
                result = await self.rag_service.retrieve_context(query, top_k=3)

                # Function call 결과를 OpenAI로 전달
                response = {
                    "type": "conversation.item.create",
                    "item": {
                        "type": "function_call_output",
                        "call_id": data.get("call_id"),
                        "output": json.dumps({"context": result})
                    }
                }
                await openai_ws.send_text(json.dumps(response))

        except Exception as e:
            print(f"Function call error: {str(e)}")

    def get_session_config(self):
        """세션 설정 반환"""
        return {
            "type": "session.update",
            "session": {
                "modalities": ["text", "audio"],
                "instructions": """당신은 친절하고 전문적인 AI 상담원입니다.
사용자의 질문에 정확하고 도움이 되는 답변을 제공하세요.
필요한 경우 지식 베이스를 검색하여 정확한 정보를 제공하세요.""",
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
                        "description": "지식 베이스에서 관련 정보를 검색합니다.",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "query": {
                                    "type": "string",
                                    "description": "검색할 쿼리"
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
