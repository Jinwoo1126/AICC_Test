from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # OpenAI API 설정
    OPENAI_API_KEY: str
    OPENAI_MODEL: str = "gpt-4"

    # Vector DB 설정
    VECTOR_DB_TYPE: str = "chromadb"  # chromadb, pinecone, qdrant
    CHROMA_PERSIST_DIR: str = "./data/chroma"

    # Pinecone 설정 (옵션)
    PINECONE_API_KEY: Optional[str] = None
    PINECONE_ENVIRONMENT: Optional[str] = None
    PINECONE_INDEX_NAME: Optional[str] = None

    # 임베딩 설정
    EMBEDDING_MODEL: str = "text-embedding-3-small"

    # 서버 설정
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = True

    # STT/TTS 설정
    STT_MODEL: str = "whisper-1"
    TTS_MODEL: str = "tts-1"
    TTS_VOICE: str = "alloy"  # alloy, echo, fable, onyx, nova, shimmer

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
