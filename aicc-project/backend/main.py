import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.websocket import router as websocket_router
from app.api.realtime_websocket import router as realtime_router
from app.api.routes import router as api_router
from app.config import settings

app = FastAPI(title="AICC Backend Server", version="1.0.0")

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 프로덕션에서는 특정 도메인으로 제한
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 라우터 등록
app.include_router(realtime_router, prefix="/ws", tags=["realtime"])  # 새로운 Realtime API
app.include_router(websocket_router, prefix="/ws", tags=["websocket"])  # 기존 방식 (백업)
app.include_router(api_router, prefix="/api", tags=["api"])


@app.get("/")
async def root():
    return {"message": "AICC Backend Server is running"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
