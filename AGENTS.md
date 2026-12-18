# Agent Instructions (Read Automatically on Every Session)

Before writing any script, editing any scene/plan, or running any render in this repository:

1. **Read [`CLAUDE.md`](CLAUDE.md)** for the command map and beginner-friendly communication rules.
2. **Read [`my-notes/what-works.md`](my-notes/what-works.md)** from the top (`Latest Session Preferences` takes priority over older notes).
3. **Read [`bounce/STORY_PIPELINE.md`](bounce/STORY_PIPELINE.md)** for staging and validation rules.

Never wait for the user to remind you of their preferences:
- Never use overly vibrant or neon-washed color themes; keep colors muted/natural (`sad_overcast`, muted `starry_night`).
- Never use Quaternius models (CC0 Kenney/KayKit/custom only).
- Avoid `"In This Town..."` trope fatigue in titles and hooks (unless explicitly requested); open *in media res* with the `0:00` visual matching the first spoken line and the inciting incident within 3–5s.
- Always render a `540x960` preview (`--jobs 2 --music-db 120` on AMD GPUs) and get approval before running `1080x1920` `final`.
