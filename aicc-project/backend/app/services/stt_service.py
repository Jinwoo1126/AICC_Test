import openai
from openai import AsyncOpenAI
from app.config import settings
import io


class STTService:
    """OpenAI Whisper를 사용한 음성-텍스트 변환 서비스"""

    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.STT_MODEL

    async def transcribe(self, audio_data: bytes) -> str:
        """
        음성 데이터를 텍스트로 변환

        Args:
            audio_data: 오디오 바이너리 데이터

        Returns:
            변환된 텍스트
        """
        try:
            # 바이트 데이터를 파일 객체로 변환
            audio_file = io.BytesIO(audio_data)
            audio_file.name = "audio.wav"  # 파일명 필요

            # Whisper API 호출
            transcription = await self.client.audio.transcriptions.create(
                model=self.model,
                file=audio_file,
                language="ko"  # 한국어 지정
            )

            return transcription.text

        except Exception as e:
            print(f"STT Error: {str(e)}")
            raise Exception(f"음성 인식 실패: {str(e)}")

    async def transcribe_stream(self, audio_stream):
        """
        실시간 스트리밍 음성 인식 (향후 구현)

        Args:
            audio_stream: 오디오 스트림

        Yields:
            부분 인식 결과
        """
        # TODO: 실시간 스트리밍 구현
        pass
