from __future__ import annotations

import edge_tts

from app.config import (
    DEFAULT_PITCH,
    DEFAULT_RATE,
    DEFAULT_VOLUME,
    VOICE_CACHE_EXPIRE,
    VOICE_CACHE_FILE,
)
from app.logger import logger
from app.utils import cache_is_fresh, load_json, normalize_edge_parameter, save_json


async def get_voice_list():
    if cache_is_fresh(VOICE_CACHE_FILE, VOICE_CACHE_EXPIRE):
        cached = load_json(VOICE_CACHE_FILE)
        if cached is not None:
            return cached

    logger.info("Refreshing Microsoft Edge voice list")
    voices = await edge_tts.list_voices()
    result = [
        {
            "name": voice["ShortName"],
            "gender": voice.get("Gender", "Unknown"),
            "locale": voice.get("Locale", ""),
        }
        for voice in voices
        if "zh" in voice.get("Locale", "").lower()
    ]
    save_json(VOICE_CACHE_FILE, result)
    return result


def speed_to_rate(speed: float | None) -> str:
    """Convert OpenAI-style speed (1.0 = normal) into Edge-TTS rate percent."""
    if speed is None:
        return DEFAULT_RATE
    # Keep speech understandable and within a conservative Edge-TTS range.
    percent = round((float(speed) - 1.0) * 100)
    percent = max(-50, min(100, percent))
    return f"{percent:+d}%"


async def stream_audio(
    text: str,
    voice: str | None = None,
    rate: str | int | float | None = None,
    pitch: str | int | float | None = None,
    volume: str | int | float | None = None,
    speed: float | None = None,
):
    selected_voice = voice or "zh-CN-XiaoxiaoNeural"
    selected_rate = speed_to_rate(speed) if speed is not None else normalize_edge_parameter(rate, DEFAULT_RATE, "%")
    selected_pitch = normalize_edge_parameter(pitch, DEFAULT_PITCH, "Hz")
    selected_volume = normalize_edge_parameter(volume, DEFAULT_VOLUME, "%")

    logger.info(
        "TTS request voice=%s rate=%s pitch=%s volume=%s chars=%d",
        selected_voice,
        selected_rate,
        selected_pitch,
        selected_volume,
        len(text),
    )

    communicate = edge_tts.Communicate(
        text=text,
        voice=selected_voice,
        rate=selected_rate,
        pitch=selected_pitch,
        volume=selected_volume,
    )
    async for chunk in communicate.stream():
        if chunk.get("type") == "audio" and chunk.get("data"):
            yield chunk["data"]
