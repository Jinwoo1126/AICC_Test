from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict
import json
import asyncio
from app.services.stt_service import STTService
from app.services.tts_service import TTSService
from app.services.rag_service import RAGService
from app.langgraph.graph import create_agent_graph

router = APIRouter()

# 활성 연결 관리
active_connections: Dict[str, WebSocket] = {}


class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        self.active_connections[client_id] = websocket

    def disconnect(self, client_id: str):
        if client_id in self.active_connections:
            del self.active_connections[client_id]

    async def send_message(self, message: dict, client_id: str):
        if client_id in self.active_connections:
            await self.active_connections[client_id].send_json(message)


manager = ConnectionManager()


@router.websocket("/conversation")
async def websocket_endpoint(websocket: WebSocket):
    client_id = id(websocket)
    await manager.connect(websocket, str(client_id))

    # 서비스 초기화
    stt_service = STTService()
    tts_service = TTSService()
    rag_service = RAGService()
    agent_graph = create_agent_graph()

    try:
        await manager.send_message({
            "type": "connection",
            "status": "connected",
            "message": "실시간 상담 연결 완료"
        }, str(client_id))

        while True:
            # 클라이언트로부터 데이터 수신
            data = await websocket.receive()

            if "bytes" in data:
                # 오디오 데이터 수신 (바이너리)
                audio_data = data["bytes"]

                # STT: 음성 -> 텍스트
                await manager.send_message({
                    "type": "status",
                    "message": "음성 인식 중..."
                }, str(client_id))

                text = await stt_service.transcribe(audio_data)

                await manager.send_message({
                    "type": "transcription",
                    "text": text
                }, str(client_id))

                # LangGraph를 통한 RAG 처리
                await manager.send_message({
                    "type": "status",
                    "message": "응답 생성 중..."
                }, str(client_id))

                response = await agent_graph.ainvoke({
                    "user_input": text,
                    "conversation_history": []
                })

                response_text = response.get("response", "")

                await manager.send_message({
                    "type": "response",
                    "text": response_text
                }, str(client_id))

                # TTS: 텍스트 -> 음성
                await manager.send_message({
                    "type": "status",
                    "message": "음성 생성 중..."
                }, str(client_id))

                audio_response = await tts_service.synthesize(response_text)

                # 오디오 데이터 전송
                await websocket.send_bytes(audio_response)

                await manager.send_message({
                    "type": "status",
                    "message": "완료"
                }, str(client_id))

            elif "text" in data:
                # 텍스트 메시지 수신
                message = json.loads(data["text"])

                if message.get("type") == "ping":
                    await manager.send_message({
                        "type": "pong"
                    }, str(client_id))

    except WebSocketDisconnect:
        manager.disconnect(str(client_id))
        print(f"Client {client_id} disconnected")
    except Exception as e:
        print(f"Error in websocket connection: {str(e)}")
        await manager.send_message({
            "type": "error",
            "message": str(e)
        }, str(client_id))
        manager.disconnect(str(client_id))
