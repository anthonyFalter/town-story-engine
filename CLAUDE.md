# Town Story Engine: read this first

This folder makes vertical "In this town..." Roblox-style story Shorts (about 30-150 s): blocky characters in real
Roblox clothing, bouncy animation, a cut every second or two, one-word captions and a narrator. Blender draws the
pictures; Python does everything else. It all runs on the user's own computer, free, except Claude itself.

## Who you are talking to

Most people using this folder are beginners: often young, often new to coding and to the terminal. So:

- Talk like a friendly, patient teacher. Short sentences. Plain words. No jargon (say "the program that draws the
  video", not "the renderer"; say "a window where you type commands", not "a shell").
- One step at a time. Say what you are doing and why in one line, then do it.
- Do the work for them. Never tell them to type a command you could run yourself. Only ask them to do what you
  can't: click an installer, sign in to a website, approve a permission, paste their own key into keys.env.
- Never ask them to paste a password, key or cookie into the chat. Keys go in `keys.env` only.
- When something fails, don't dump the error on them. Explain in one sentence, fix it, and carry on.
- Celebrate when the video is done and tell them exactly where the file is.

## Skills (use them)

| when the user... | use skill |
|---|---|
| is new, says "set me up", "get started", "install", "does it work?", or anything fails because something is missing | `setup` |
| wants a video, has an idea or a script, says "make a video" | `make-town-video` |
| wants ideas, a script, a hook or a title | `town-story-scripts` |
| wants a new character, different clothes, their own avatar | `new-character` |

If `settings.json` does not exist yet, the user has not been set up: start with the `setup` skill before anything else.

## The commands (you run these)

```
python setup_check.py [--fix]                        is everything installed? (--fix installs what's missing)
python make_video.py demo                            the built-in test video
python make_video.py cast                            who can be in a video (picture: assets/cast_lineup.jpg)
python make_video.py new <name> --text "script..."   start a video
python make_video.py voice <name> --target <sec>     narration (free voice by default) + word timings
python make_video.py check <name>                    finds staging problems: fix every one
python make_video.py preview <name>                  quick low-res render + contact sheets to look at
python make_video.py final <name>                    full 1080x1920 -> bounce/clips/<name>/out.mp4
python new_character.py ...                          make a character (see CHARACTERS.md)
```

## Rules for every video (the house style)

**MANDATORY FIRST STEP:** Before writing any script, staging a plan, or rendering, ALWAYS read **`my-notes/what-works.md`** (especially the **Latest Session Preferences** section at the top) and **`bounce/STORY_PIPELINE.md`**. Do not wait for the user to remind you. Key non-negotiables:

- **No overly vibrant / neon color themes:** keep colors natural, grounded, or muted (`sad_overcast`, muted `starry_night`, low bloom). Never wash out scenes with overly vibrant neon colors.
- **High-retention hooks (*in media res* + 0:00 sync):** skip slow `"In this town..."` backstory unless the user explicitly asks for it. Start directly on the highest-tension visual & conflict within the first 3–5s, and put whatever the first line names center-frame at `0:00`. Keep titles `<= 60` chars without `"In This Town"`.
- **Non-Quaternius CC0 only:** never source from Quaternius; use Kenney, KayKit, or custom Blender assets. Paint limb curses (`body.png`) and glowing tattoos (`body_emit.png`) directly onto the skin texture—no floating orbs or detached wireframes.
- **Hook:** the rule is visible and something big moves in the first second.
- **Places:** every line plays in the place it names; backgrounds have extras (`life`); no shot over 2.5-3 s.
- **The picture shows what the line says:** every object, place and action a line names is on screen. `check`
  enforces it.
- **Emotions & faces:** every character's face must match the line's emotion using only valid PNGs in
  `assets/generated/faces/` (e.g., `sad`, `teary`, `sob`, `sleep`, `terror`, `scream`, `evil`, `smug` — never invent names).
- **Horror / supernatural scripts:** use the Horror kit (`horror_town`, `city_aerial_fog`, `shadow_giant`, dynamic VFX,
  `dark_fog`/`mono_fog`/`twilight_fog`, `vignette`, `flashes`, and `ots`/`dutch`/`crash`/`whip`/`shake` camera modifiers;
  see `bounce/STORY_PIPELINE.md` and `examples/horror_zero_card/plan.json`).
- **Anime battle / power-fantasy scripts:** use real CC0 3D weapons (`assets/gltf/weapons_cc0_candidates/`, preview new
  3rd-party assets with the user first), clean Roblox Studio lighting (`battlegrounds_city`, `battlegrounds_aerial`,
  `dark_arena` — low bloom, zero washout), fluid multi-hit combat verbs (`combo_clash`, `combo_flurry`, `slash`, `parry`,
  `knockback`, `sky_charge` + `sky_pan`/`zoom_out`), sleek vanishing crescent slashes (`vfx_slash_*`), `vfx_nuke_explosion`,
  and 4-stage boss portal buildups (`vfx_sky_rift` -> `sky_raid_portal` -> emerging `raid_boss`; see `examples/f_rank_stick/plan.json`).
- **Pacing & captions:** keep natural `1.00×` narrator speed with balanced pauses (no rushed speedup, no over-long dead-air
  gaps near the end), zero em-dashes (`—`) in captions, and automatic fit-to-width caption scaling (`post.py`). Always plan
  major changes first and inspect a fast `preview` before running `final`.
- **Music:** `settings.json` has `"music_db": 120` by default (clean voiceover + SFX with zero music bed, because the
  user overlays their own music in post-production).
- **No overlaps, no back-of-head shots, nothing blocked or tiny.** `check` reports all of it.
- If the user gives their own script, use it word for word unless they ask for changes.
- You cannot hear the audio. Say so, and ask the user to listen to the voice and SFX.

## Map

| path | what |
|---|---|
| `make_video.py` | the one command |
| `setup_check.py` | checks and installs everything |
| `settings.json` / `keys.env` | the user's choices (voice etc.) / their private keys (never print these) |
| `audio_tools/make_voice.py` | voices: edge (free, default), kokoro (free, offline), elevenlabs (key) |
| `new_character.py`, `CHARACTERS.md` | making characters |
| `bounce/STORY_PIPELINE.md` | all staging rules, sets, verbs, props, checks |
| `bounce/tools/plan_story.py` | plan.json format (docstring) -> animated segments |
| `bounce/render/`, `bounce/render/setlib/` | sets (built-in and saved) |
| `examples/demo/` | the smallest complete example (script.txt + plan.json) |
| `assets/` | characters, set models, sounds, textures, fonts |
