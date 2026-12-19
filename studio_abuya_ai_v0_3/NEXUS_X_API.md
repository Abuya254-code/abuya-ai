# Abuya Nexus X — Video Scene Planner API

## What is available

The backend exposes `POST /video/plan`. It converts a video idea into a timed scene outline. This is a planning endpoint only: **it does not generate video clips or assemble an MP4**.

## Request

```json
{
  "prompt": "A short cinematic story about a young explorer discovering an ancient city",
  "duration_seconds": 120
}
```

- `prompt`: 1–2,000 characters.
- `duration_seconds`: 15–120 seconds; defaults to 30.
- Scenes are planned in chunks of up to 8 seconds. A 120-second request produces 15 scenes.

## Response

The response contains the requested total duration, scene count, scene numbers, titles, durations and descriptions. It includes `generation_connected: false` to make the current limitation clear.

## Example

```bash
curl -X POST "http://127.0.0.1:8000/video/plan" \
  -H "Content-Type: application/json" \
  -d '{"prompt":"A journey across Kenya","duration_seconds":120}'
```

## Work still required for real video generation

1. Select a video provider and verify its API, age requirements, pricing and free limits.
2. Implement a server-side provider adapter and secure job handling.
3. Generate each scene, track failures and allow individual retries.
4. Assemble the completed clips in order and add permitted audio.
5. Return a preview and exportable video file.

Start with a short test. Do not promise a two-minute finished video until the provider, generation pipeline, storage and assembly process have all been tested.
