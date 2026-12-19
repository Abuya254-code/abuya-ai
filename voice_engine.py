"""Speech generation adapter for Abuya Nexus V.

This first adapter uses the online edge-tts service. It is not an Abuya-owned
voice model and requires an internet connection.
"""
import asyncio
import os
import tempfile
from pathlib import Path

import edge_tts

VOICE_PRESETS = {
    "Narrator": "en-US-GuyNeural",
    "Friendly": "en-US-AriaNeural",
    "News": "en-US-DavisNeural",
    "Calm": "en-GB-SoniaNeural",
}


async def create_speech_file(text: str, style: str) -> str:
    """Create an MP3 file and return its temporary path."""
    if style not in VOICE_PRESETS:
        raise ValueError("Unsupported voice style.")

    file_descriptor, audio_path = tempfile.mkstemp(prefix="abuya_voice_", suffix=".mp3")
    os.close(file_descriptor)

    try:
        communicator = edge_tts.Communicate(text, VOICE_PRESETS[style])
        await asyncio.wait_for(communicator.save(audio_path), timeout=90)
        if not Path(audio_path).is_file() or Path(audio_path).stat().st_size == 0:
            raise RuntimeError("The speech service returned an empty audio file.")
        return audio_path
    except Exception:
        try:
            os.remove(audio_path)
        except FileNotFoundError:
            pass
        raise
