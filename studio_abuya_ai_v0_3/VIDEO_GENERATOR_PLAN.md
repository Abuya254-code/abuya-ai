# Abuya Nexus X — Video Generator Plan

## Product decision
The target output is a finished video up to 120 seconds. Generate it as a sequence of shorter scenes and combine them, rather than relying on one long generation request.

## First user experience
1. User enters a prompt or story.
2. User chooses a total duration: 15, 30, 60, 90, or 120 seconds.
3. Abuya AI divides the story into short scenes.
4. Each scene has its own prompt, estimated duration, and generation status.
5. The user can review and regenerate an individual scene.
6. The app combines completed scenes in order into one video.
7. The final video can be previewed and exported.

## Scene planning defaults
- Aim for 5–10 seconds per scene, depending on the selected generation engine.
- A 120-second project therefore uses approximately 12–24 scenes.
- Keep the main characters, clothing, setting, visual style, and aspect ratio consistent between scenes.
- Include transitions and optional background music during final assembly.
- Show progress per scene and overall project progress.
- If one scene fails, allow retrying that scene without restarting the entire project.

## Duration presets
| Total duration | Approximate scenes at 8 seconds each |
|---|---:|
| 15 seconds | 2 |
| 30 seconds | 4 |
| 60 seconds | 8 |
| 90 seconds | 12 |
| 120 seconds | 15 |

The scene count is approximate. The app should adjust the final scene duration to match the requested total.

## Technical architecture
- Mobile app: prompt editor, duration selector, scene list, progress, preview and export.
- Backend: create project, split story into scenes, submit scene jobs, track job status, and assemble outputs.
- Generation provider: connect an available video-generation API behind a provider adapter. Keep provider-specific code out of the mobile UI.
- Assembly: use a server-side media tool such as FFmpeg to join scenes, normalize dimensions/frame rate/audio, and add transitions where supported.
- Storage: store source prompts, scene outputs, and final exports with access controls and expiry policies.

## Important constraints
- A two-minute final video is a product target, not a promise that a free provider can generate it in one request.
- Providers may limit clip length, daily credits, queue priority, resolution, or watermark removal.
- Do not start paid jobs without clearly showing the user any cost and obtaining confirmation.
- Never promise that a provider supports a feature until its current API documentation and account limits have been checked.
- Keep an original, user-owned or properly licensed audio track; do not imitate a real person's voice without permission.

## Development phases
1. Build the mobile scene-planning interface using mock scene data.
2. Add backend project and scene-job endpoints.
3. Select and test a video provider with suitable free-tier limits.
4. Add scene generation and retry handling.
5. Add video assembly and export.
6. Test a complete 15-second sample before scaling toward 120 seconds.
