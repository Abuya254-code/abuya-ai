import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

import main


class VoiceApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(main.app)

    def test_health_reports_project(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["project"], "Abuya AI")

    def test_voice_styles_are_available(self):
        response = self.client.get("/voice/styles")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["styles"],
            ["Narrator", "Friendly", "News", "Calm"],
        )

    def test_blank_voice_text_is_rejected(self):
        response = self.client.post(
            "/voice/generate",
            json={"text": "   ", "style": "Narrator"},
        )
        self.assertEqual(response.status_code, 422)

    def test_invalid_voice_style_is_rejected(self):
        response = self.client.post(
            "/voice/generate",
            json={"text": "Hello from Abuya AI", "style": "Unknown"},
        )
        self.assertEqual(response.status_code, 422)

    def test_voice_endpoint_returns_mp3_and_cleans_temp_file(self):
        descriptor, audio_path = tempfile.mkstemp(suffix=".mp3")
        os.close(descriptor)
        Path(audio_path).write_bytes(b"fake-mp3-audio")

        with patch.object(
            main,
            "create_speech_file",
            new=AsyncMock(return_value=audio_path),
        ):
            response = self.client.post(
                "/voice/generate",
                json={"text": "Hello from Abuya AI", "style": "Narrator"},
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["content-type"], "audio/mpeg")
        self.assertEqual(response.content, b"fake-mp3-audio")
        self.assertFalse(Path(audio_path).exists())


if __name__ == "__main__":
    unittest.main()
