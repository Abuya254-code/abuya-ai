# abuya-ai
Abuya AI — An independent AI research and development platform for chat, image, video and voice intelligence.

## Current backend prototypes

The FastAPI backend currently includes:
- `POST /chat` — language response prototype.
- `GET /voice/styles` and `POST /voice/generate` — third-party text-to-speech adapter.
- `POST /video/plan` — creates a timed scene outline (not video files).
- `POST /music/brief` — prepares a song brief (not audio).

See the API guides in `studio_abuya_ai_v0_3/` for request examples and current limitations. Voice, video and music still need mobile integration and/or real media-generation provider connections.
