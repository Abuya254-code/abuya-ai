# Nexus X Video Provider Integration

## Current status

Nexus X can create a scene plan for projects from 15 to 120 seconds. It does not yet render video clips. The API now exposes:

- `GET /video/status` — reports whether a provider key is configured.
- `POST /video/plan` — creates the scene list.
- `POST /video/generate` — returns HTTP 503 until a real provider adapter is installed.

This is intentional: the app must never report a generated video when no MP4 exists.

## Provider adapter contract

The first real provider adapter must:

1. Accept one scene prompt and a requested short clip duration.
2. Submit an asynchronous generation job.
3. Return a provider job ID.
4. Poll job status safely, with a timeout and retry limit.
5. Return a downloadable MP4 URL or file.
6. Report failures without exposing API keys or private provider responses.

The orchestration layer will generate each scene separately, preserve the scene order, and pass completed clips to a server-side video assembler. The project duration remains capped at 120 seconds. A two-minute project is a sequence of short generated clips, not one two-minute model request.

## Provider selection

A provider must be checked for all of the following before integration:

- API access is included in a genuinely usable free tier, or the user explicitly approves a known cost.
- Maximum clip length and supported resolution.
- Whether generated clips can be downloaded and assembled.
- API terms, account eligibility, data handling, and output licensing.
- Rate limits, queue behavior, and whether free credits expire.

A free web-app plan does not automatically include free API usage. Never assume an API is unlimited or free because its website offers a free trial.

## Secret handling

- Store provider credentials only as server-side environment secrets.
- Never put an API key in the Android app, GitHub source files, logs, or responses.
- Use a test project and a short clip before enabling multi-scene generation.
- Do not start paid generation without showing the estimated cost and getting approval.

## Next implementation milestone

Choose and verify one provider, implement its adapter, then generate and download one short test clip. Only after that works should the API enable multi-scene jobs and MP4 assembly.
