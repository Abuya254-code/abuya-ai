import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

import main


class AbuyaApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(main.app)

    def test_health_reports_project(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["project"], "Abuya AI")
        self.assertEqual(response.json()["video_service"], "scene planner only")

    def test_video_status_reports_provider_not_configured_by_default(self):
        with patch.dict(os.environ, {}, clear=True):
            response = self.client.get("/video/status")
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertFalse(body["provider_configured"])
        self.assertFalse(body["generation_available"])
        self.assertEqual(body["maximum_project_duration_seconds"], 120)

    def test_video_generate_returns_clear_not_configured_response(self):
        response = self.client.post("/video/generate")
        self.assertEqual(response.status_code, 503)
        self.assertIn("not connected yet", response.json()["detail"])
    def test_video_plan_creates_scenes_for_two_minutes(self):
        response = self.client.post(
            "/video/plan",
            json={"prompt": "A journey across Kenya", "duration_seconds": 120},
        )
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["scene_count"], 15)
        self.assertEqual(sum(scene["duration_seconds"] for scene in body["scenes"]), 120)
        self.assertFalse(body["generation_connected"])

    def test_video_plan_rejects_duration_over_two_minutes(self):
        response = self.client.post(
            "/video/plan",
            json={"prompt": "A story", "duration_seconds": 121},
        )
        self.assertEqual(response.status_code, 422)

    def test_video_plan_rejects_blank_prompt(self):
        response = self.client.post(
            "/video/plan",
            json={"prompt": "   ", "duration_seconds": 30},
        )
        self.assertEqual(response.status_code, 422)

    def test_music_brief_prepares_original_song_direction(self):
        response = self.client.post(
            "/music/brief",
            json={
                "idea": "A hopeful song about chasing dreams",
                "genre": "Afrobeat",
                "mood": "Uplifting",
                "duration_seconds": 120,
            },
        )
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["genre"], "Afrobeat")
        self.assertEqual(body["mood"], "Uplifting")
        self.assertFalse(body["audio_generation_connected"])
        self.assertIn("original", body["creative_direction"])

    def test_music_brief_rejects_unknown_genre(self):
        response = self.client.post(
            "/music/brief",
            json={"idea": "A song", "genre": "Unknown"},
        )
        self.assertEqual(response.status_code, 422)

    def test_music_brief_rejects_blank_idea(self):
        response = self.client.post(
            "/music/brief",
            json={"idea": "   "},
        )
        self.assertEqual(response.status_code, 422)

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
