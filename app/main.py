from __future__ import annotations

import time
from typing import Literal

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from app.config import (
    ALLOW_ORIGINS,
    API_KEY,
    APP_NAME,
    DEFAULT_PITCH,
    DEFAULT_RATE,
    DEFAULT_VOICE,
    DEFAULT_VOLUME,
    MAX_TEXT_LENGTH,
    VERSION,
)
from app.logger import logger
from app.services.edge import get_voice_list, stream_audio

app = FastAPI(title=APP_NAME, version=VERSION, description="Microsoft Edge online TTS gateway")
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOW_ORIGINS,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)
START_TIME = time.time()
REQUEST_COUNT = 0


async def verify_api_key(authorization: str | None = Header(default=None)):
    if not API_KEY:
        return
    expected = f"Bearer {API_KEY}"
    if authorization != expected:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


class LegacyTTSRequest(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_TEXT_LENGTH)
    voice: str = DEFAULT_VOICE
    rate: str = DEFAULT_RATE
    pitch: str = DEFAULT_PITCH
    volume: str = DEFAULT_VOLUME


class OpenAISpeechRequest(BaseModel):
    model: str = "tts-1"
    input: str = Field(min_length=1, max_length=MAX_TEXT_LENGTH)
    voice: str = DEFAULT_VOICE
    response_format: Literal["mp3", "mpeg"] = "mp3"
    speed: float = Field(default=1.0, ge=0.5, le=2.0)


@app.get("/")
async def root():
    return {"service": APP_NAME, "version": VERSION, "status": "running"}


@app.get("/health")
async def health():
    return {"status": "ok", "version": VERSION}


@app.get("/stats", dependencies=[Depends(verify_api_key)])
async def stats():
    return {"uptime_seconds": int(time.time() - START_TIME), "requests": REQUEST_COUNT}


@app.get("/voices", dependencies=[Depends(verify_api_key)])
async def voices():
    return await get_voice_list()


@app.post("/tts", dependencies=[Depends(verify_api_key)])
async def legacy_tts(request: LegacyTTSRequest):
    global REQUEST_COUNT
    REQUEST_COUNT += 1
    return StreamingResponse(
        stream_audio(
            text=request.text,
            voice=request.voice,
            rate=request.rate,
            pitch=request.pitch,
            volume=request.volume,
        ),
        media_type="audio/mpeg",
        headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"},
    )


@app.post("/v1/audio/speech", dependencies=[Depends(verify_api_key)])
async def openai_speech(request: OpenAISpeechRequest):
    global REQUEST_COUNT
    REQUEST_COUNT += 1
    logger.info("OpenAI-compatible speech request model=%s", request.model)
    return StreamingResponse(
        stream_audio(text=request.input, voice=request.voice, speed=request.speed),
        media_type="audio/mpeg",
        headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"},
    )
