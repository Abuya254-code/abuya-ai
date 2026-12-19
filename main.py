import asyncio
import os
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
    version="0.6.0"
)


class ChatRequest(BaseModel):
    message: str


class VoiceRequest(BaseModel):
    text: str = Field(min_length=1, max_length=4000)
    style: str = Field(default="Narrator", pattern="^(Narrator|Friendly|News|Calm)$")


class VideoPlanRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=2000)
    duration_seconds: int = Field(default=30, ge=15, le=120)


class MusicBriefRequest(BaseModel):
    idea: str = Field(min_length=1, max_length=1000)
    genre: str = Field(default="Pop", pattern="^(Pop|Afrobeat|Hip-hop|Acoustic)$")
    mood: str = Field(default="Uplifting", pattern="^(Uplifting|Peaceful|Energetic|Emotional)$")
    duration_seconds: int = Field(default=120, ge=30, le=180)


def build_video_plan(prompt: str, duration_seconds: int):
    titles = [
        "Opening shot", "Introduce the subject", "Build the story",
        "A closer look", "The main moment", "A change of scene",
        "Show the details", "The turning point", "Final sequence",
        "Closing shot", "End card", "Final moment"
    ]
    clean_prompt = prompt.strip()
    scene_count = (duration_seconds + 7) // 8
    scenes = []
    remaining = duration_seconds

    for index in range(scene_count):
        seconds = min(8, remaining)
        if index == 0:
            description = f"Establish the setting and introduce: {clean_prompt}"
        elif index == scene_count - 1:
            description = "Bring the story to a clear, satisfying ending."
        else:
            description = (
                f"Continue the story of {clean_prompt}. Keep the same characters, "
                "visual style and setting consistent."
            )
        scenes.append({
            "scene_number": index + 1,
            "title": titles[index % len(titles)],
            "duration_seconds": seconds,
            "description": description
        })
        remaining -= seconds

    return scenes


def build_music_brief(idea: str, genre: str, mood: str, duration_seconds: int):
    clean_idea = idea.strip()
    return {
        "title_idea": clean_idea[:80],
        "concept": clean_idea,
        "genre": genre,
        "mood": mood,
        "duration_seconds": duration_seconds,
        "structure": [
            {"section": "Intro", "purpose": "Introduce the musical atmosphere."},
            {"section": "Verse 1", "purpose": "Introduce the song's main idea."},
            {"section": "Chorus", "purpose": "Present a memorable original hook."},
            {"section": "Verse 2", "purpose": "Develop the idea with new details."},
            {"section": "Final chorus and outro", "purpose": "Resolve the song naturally."}
        ],
        "creative_direction": (
            f"Create an original {genre} song with a {mood.lower()} mood, "
            f"based on this idea: {clean_idea}. Use original melodies and lyrics."
        ),
        "audio_generation_connected": False,
        "notice": "This endpoint prepares a song brief only. It does not create audio."
    }


@app.get("/")
def home():
    return {
        "name": "Abuya AI",
        "version": "0.6.0",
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
        "version": "0.5.0",
        "voice_service": "edge-tts adapter",
        "video_service": "provider not configured",
        "music_service": "song brief planner only"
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


@app.post("/music/brief")
def music_brief(request: MusicBriefRequest):
    if not request.idea.strip():
        raise HTTPException(status_code=422, detail="Song idea cannot be blank.")

    return build_music_brief(
        request.idea,
        request.genre,
        request.mood,
        request.duration_seconds
    )


@app.get("/video/status")
def video_status():
    configured = bool(os.getenv("ABUYA_VIDEO_API_KEY"))
    return {
        "provider_configured": configured,
        "provider": os.getenv("ABUYA_VIDEO_PROVIDER", "none") if configured else None,
        "generation_available": False,
        "maximum_project_duration_seconds": 120,
        "notice": "A provider adapter and valid server-side API key are required before real video generation can be enabled."
    }


@app.post("/video/generate")
def video_generate():
    raise HTTPException(
        status_code=503,
        detail="Real video generation is not connected yet. The scene planner is available, but no provider has been configured."
    )


@app.post("/video/plan")
def video_plan(request: VideoPlanRequest):
    if not request.prompt.strip():
        raise HTTPException(status_code=422, detail="Video idea cannot be blank.")

    scenes = build_video_plan(request.prompt, request.duration_seconds)
    return {
        "project": "Abuya AI",
        "status": "plan_created",
        "generation_connected": False,
        "duration_seconds": request.duration_seconds,
        "scene_count": len(scenes),
        "scenes": scenes,
        "notice": "This endpoint creates a scene plan only. It does not generate video files."
    }
