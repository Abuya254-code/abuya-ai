import asyncio
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from starlette.background import BackgroundTask

from ai_engine import generate_reply
from voice_engine import VOICE_PRESETS, create_speech_file

app = FastAPI(
    title="Abuya AI",
    description="Independent AI research and development platform",
    version="0.4.0"
)


class ChatRequest(BaseModel):
    message: str


class VoiceRequest(BaseModel):
    text: str = Field(min_length=1, max_length=4000)
    style: str = Field(default="Narrator", pattern="^(Narrator|Friendly|News|Calm)$")


@app.get("/")
def home():
    return {
        "name": "Abuya AI",
        "version": "0.4.0",
        "status": "online"
    }


@app.post("/chat")
def chat(request: ChatRequest):
    reply = generate_reply(request.message)
    return {
        "reply": reply,
        "message_received": request.message
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "project": "Abuya AI",
        "version": "0.4.0",
        "voice_service": "edge-tts adapter"
    }


@app.get("/voice/styles")
def voice_styles():
    return {"styles": list(VOICE_PRESETS.keys())}


@app.post("/voice/generate")
async def generate_voice(request: VoiceRequest):
    if not request.text.strip():
        raise HTTPException(status_code=422, detail="Text cannot be blank.")

    try:
        audio_path = await create_speech_file(request.text.strip(), request.style)
    except asyncio.TimeoutError:
        raise HTTPException(status_code=504, detail="Speech generation timed out. Please try again.")
    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail="The speech provider could not create audio. Please try again later."
        ) from error

    path = Path(audio_path)
    return FileResponse(
        path=str(path),
        media_type="audio/mpeg",
        filename="abuya_voice.mp3",
        background=BackgroundTask(path.unlink, missing_ok=True),
        headers={"X-Abuya-Voice-Style": request.style}
    )
