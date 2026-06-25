import asyncio
import base64
import logging

from fastapi import APIRouter, HTTPException
from openai import OpenAI

from api.schema import TTSRequest, TTSResponse
from config.app_config import settings

logger = logging.getLogger(__name__)

tts_router = APIRouter()


def _call_mimo_tts(text: str, voice: str) -> bytes:
    """同步调用 MiMo TTS，返回 WAV 音频字节。"""
    client = OpenAI(api_key=settings.MIMO_API_KEY, base_url=settings.MIMO_BASE_URL)
    completion = client.chat.completions.create(
        model=settings.MIMO_MODEL,
        messages=[
            {"role": "user", "content": "用自然亲切的语气朗读以下内容"},
            {"role": "assistant", "content": text},
        ],
        audio={"format": "wav", "voice": voice},
    )
    return base64.b64decode(completion.choices[0].message.audio.data)


@tts_router.post("/api/tts", response_model=TTSResponse)
async def text_to_speech(req: TTSRequest):
    """将文本转换为语音，返回 base64 编码的 WAV 音频。"""
    try:
        audio_bytes = await asyncio.get_event_loop().run_in_executor(
            None, _call_mimo_tts, req.text, req.voice
        )
        return TTSResponse(audio_base64=base64.b64encode(audio_bytes).decode())
    except Exception as e:
        logger.exception("TTS 调用失败")
        raise HTTPException(status_code=500, detail=f"TTS 生成失败: {e}")
