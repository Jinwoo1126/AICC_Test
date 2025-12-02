from openai import AsyncOpenAI
from app.config import settings


class TTSService:
    """OpenAI TTS를 사용한 텍스트-음성 변환 서비스"""

    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.TTS_MODEL
        self.voice = settings.TTS_VOICE

    async def synthesize(self, text: str, voice: str = None) -> bytes:
        """
        텍스트를 음성으로 변환

        Args:
            text: 변환할 텍스트
            voice: 음성 종류 (alloy, echo, fable, onyx, nova, shimmer)

        Returns:
            오디오 바이너리 데이터
        """
        try:
            if not text or text.strip() == "":
                raise ValueError("변환할 텍스트가 비어있습니다.")

            # 사용할 음성 선택
            selected_voice = voice or self.voice

            # TTS API 호출
            response = await self.client.audio.speech.create(
                model=self.model,
                voice=selected_voice,
                input=text,
                response_format="mp3"  # mp3, opus, aac, flac
            )

            # 오디오 데이터를 바이트로 읽기
            audio_data = response.content

            return audio_data

        except Exception as e:
            print(f"TTS Error: {str(e)}")
            raise Exception(f"음성 합성 실패: {str(e)}")

    async def synthesize_stream(self, text: str, voice: str = None):
        """
        실시간 스트리밍 음성 합성

        Args:
            text: 변환할 텍스트
            voice: 음성 종류

        Yields:
            오디오 청크
        """
        try:
            selected_voice = voice or self.voice

            response = await self.client.audio.speech.create(
                model=self.model,
                voice=selected_voice,
                input=text,
                response_format="mp3"
            )

            # 스트리밍으로 오디오 청크 전송
            async for chunk in response.iter_bytes(chunk_size=1024):
                yield chunk

        except Exception as e:
            print(f"TTS Streaming Error: {str(e)}")
            raise Exception(f"음성 스트리밍 실패: {str(e)}")
