# Abuya Nexus M — Music API (song brief prototype)

## What is available

The backend exposes `POST /music/brief`. It turns a song idea and a few choices into a structured creative brief for a future music-generation provider.

**This does not generate lyrics, a melody, or an audio file.** Audio generation is not connected yet, and no music provider or API key is configured.

## Request

```json
{
  "idea": "A hopeful song about chasing dreams",
  "genre": "Afrobeat",
  "mood": "Uplifting",
  "duration_seconds": 120
}
```

- `idea`: 1–1,000 characters.
- `genre`: `Pop`, `Afrobeat`, `Hip-hop`, or `Acoustic`.
- `mood`: `Uplifting`, `Peaceful`, `Energetic`, or `Emotional`.
- `duration_seconds`: 30–180 seconds; defaults to 120.

## Response

The response includes the concept, genre, mood, requested duration, a suggested song structure, and a creative direction prompt. It also returns `audio_generation_connected: false` so the app can clearly show that this is a prepared brief rather than a finished song.

## Example

```bash
curl -X POST "http://127.0.0.1:8000/music/brief" \
  -H "Content-Type: application/json" \
  -d '{"idea":"A hopeful song about chasing dreams","genre":"Afrobeat","mood":"Uplifting","duration_seconds":120}'
```

## Next step

Choose and verify a suitable music-generation provider, review its age requirements, terms, costs and free limits, then build a server-side provider adapter. Never put provider secrets in the Android app. Do not imitate a real person's voice or create a soundalike without permission.
