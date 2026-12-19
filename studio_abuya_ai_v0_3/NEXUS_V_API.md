# Abuya Nexus V — Voice API (first prototype)

## What is connected

The FastAPI backend now exposes a text-to-speech adapter using the third-party `edge-tts` Python package. It sends text to Microsoft's online Edge speech service and receives MP3 audio. This is not a trained Abuya voice model, and it needs an internet connection. Provider availability and usage rules can change.

## Endpoints

### Check available styles

`GET /voice/styles`

Returns the four styles accepted by this prototype:
- `Narrator`
- `Friendly`
- `News`
- `Calm`

### Generate speech

`POST /voice/generate`

JSON request:

```json
{
  "text": "Welcome to Abuya AI.",
  "style": "Narrator"
}
```

A successful response is an `audio/mpeg` MP3 file. The text must contain 1–4,000 characters. Supported style values are listed above.

Example command:

```bash
curl -X POST "http://127.0.0.1:8000/voice/generate" \
  -H "Content-Type: application/json" \
  -d '{"text":"Welcome to Abuya AI.","style":"Narrator"}' \
  --output abuya_voice.mp3
```

## Run the backend

Install the root dependencies:

```bash
pip install -r Requirement.txt
```

Start the API:

```bash
uvicorn main:app --reload
```

Open the API docs at `/docs` on the same server.

## Current limits

- This is a first provider adapter, not an Abuya-owned or cloned voice model.
- The mobile app has not yet been connected to the endpoint or audio playback.
- A backend must be deployed to a reachable HTTPS address before a phone app can call it from outside the developer's device.
- Do not place private credentials in the mobile app. No provider key is used by this prototype.
- Avoid sending private or sensitive text to an online speech service.
- Provider failures are returned as an API error; the app should show a retry message.

## Next development step

Set up and verify the mobile app's runtime and audio playback dependency, then connect its Voice Studio button to this API. Test with a short, non-sensitive sentence before adding longer narration.
