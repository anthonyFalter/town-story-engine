# Production Preferences & What Works

Read this file before staging or rendering any new video.

## Latest Session Preferences (2026-12-17, `black_hands` sad story) — newest, takes priority where it overlaps older notes below

**Story and script**
- Sad or misunderstood stories should feel genuinely sad: grounded stakes, sad faces, rain or overcast moods.
- **Avoid "In This Town..." trope fatigue on future scripts & Part 2s (unless the user explicitly asks for that exact line):** open *in media res* directly on the highest-tension frame and conflict (e.g. glowing runic arms, `00:01` ticking up), cutting slow `0:00–0:10` backstory. Trigger the inciting incident within the first **3–5 seconds**.
- **Match visuals to the first spoken line at `0:00` (no off-frame hooks):** whatever the opening sentence names (e.g., cursed black hands, runic arms, timer) must be center-frame immediately at `0:00` with strong visual urgency—never wait until `0:19–0:31` to show your best assets.
- **Title optimization:** avoid `"In This Town..."` in titles; keep titles under `~60` characters for mobile Shorts, swap vague nouns for high-stakes words (*"Life"* instead of *"Years"*), and tease the twist without spoiling the full climax (e.g. `Born With Hands That Steal Life... Until Tonight (Part 1)`, `My Timer Stopped at 1 Second and Started Counting Up (Part 1)`, `She Begged Me Not to Touch Her (Part 1)`).
- Anything the narration describes has to be shown clearly on screen. When a new visual appears (like the runes), add a narration line explaining it.
- End on a cliffhanger instead of resolving everything (no MC dying right away), then "Like and subscribe for next part."
- Keep the narrator at normal 1.00× speed so captions are easy to read, and don't use em-dashes.
- Aim for 28–38 seconds.

**Pre-Upload Retention Checklist (from `youtube_shorts_hook_retention_guide.md`):**
- [ ] Title avoids `"In This Town"` and is `<= 60` characters.
- [ ] First 3 seconds of audio skip world-building clichés and drop straight into stakes/conflict.
- [ ] Opening frame (`0:00`) features the strongest visual hook (glow, action, timer, or close-up).
- [ ] Audio-Visual Sync: whatever the first sentence describes is clearly visible on screen immediately.
- [ ] Inciting incident happens within the first 3–5 seconds instead of after 10+ seconds of backstory.

**Look and environments**
- **NEVER use overly vibrant, oversaturated, or neon-glow color themes** (the user hates overly vibrant/neon looks, especially for sad or grounded stories). Keep colours natural, grounded, or muted (`LOOKS["sad_overcast"]`, muted `starry_night`), with low bloom (`0.03–0.04`) and zero washed-out neon glare.
- No reused school corridors or boulder-throwing monsters. Use fresh, textured sets with sky and landmarks visible (e.g. `rainy_bridge`, `quiet_hospital_room` with real CC0 Kenney furniture).
- Only use free-for-commercial-use (CC0) assets such as Kenney or KayKit. Never Quaternius.

**Characters and props**
- Body details like Noah's black hands are painted onto the character's skin texture (`body.png`), so they move with the arm. No floating orbs or spheres.
- Glowing tattoos and runes are engraved into the arm texture with a glow layer (`body.png` + `body_emit.png`, e.g. `noah_rune` via `tools/gen_noah_rune_avatar.py`), not floating in front of the hand.
- Life counters are plain floating text with no cracked boxes or glow. The main character's is red, friends' are white.
- Use the new expressive faces (`assets/generated/faces/`), never the blank wide-eyed defaults.

**Animation and camera**
- Mostly wide and medium full-body shots. Save close-ups for one or two big emotional moments.
- Characters move in every shot and look at whoever or whatever they're interacting with, not at the camera.
- Hand-holding should be up close at the bedside. Keep the main character and furniture from blocking key moments like the orb transfer (place the MC behind/beside the bed, not between the camera and the action).
- Characters who are lying down start flat on the bed (`"lying": {...}`) and don't replay the lie-down animation on each cut.

**Workflow**
- Always render a 540×960 preview, check it, and get approval before the 1080×1920 final.
- Run `py -3.12 make_video.py check <name>` before rendering.
- Render with `story_render.py ... --jobs 2 --music-db 120` to avoid the AMD graphics crash.
- No background music; the creator adds their own afterwards.
- Remind the creator to listen to the audio, since the agent can't hear it.

**Reference clip:** `examples/black_hands/plan.json` (and `examples/black_hands/script.txt`) (sad / misunderstood: rainy bridge + hospital room, red MC life counter vs white friends' counters, bedside orb transfer, engraved glowing forearm runes, count-up cliffhanger).

---

## Workflow & Pacing
- **Plan first on major changes, and always render a fast `preview` (`540x960`) before `final` (`1080x1920`).** Visually inspect the preview contact sheets and get user approval before running the long final render.
- **Shorts Retention Calibration (Beat the 1K Seed Ceiling):**
  - Target **28–38 seconds** (~95–115 words) until channel Stayed-to-Watch (VVSA) consistently exceeds `72%+` and APV exceeds `90%+`.
  - **0–2s Hook (Mute Test):** First line `<= 10 words`, starts at `0.0s`, immediate full-body motion + unmistakable visual contrast readable with sound off.
  - **Pattern interrupts every 2–3s** (angle change, lighting shift, SFX, expression change, prop action) using *"but," "so," "until," "instead"* escalation — zero filler, zero dead air.
  - **0.5s silence/tension drop** right before the main twist, plus a **seamless grammatical loop** baked into the final line so replay connects directly into `0:00` (while still leaving a Part 2 cliffhanger).
- **Natural 1.00× narrator pacing (never rushed, always easy to read):** keep natural `1.00×` speed (never speed up to the point one-word captions are hard to read), with crisp transitions and zero long dead-air gaps.
- **Clean captions (zero em-dashes, zero edge overflow):** never leave joined em-dashes (`—`) in `script.txt` or `plan.json` (replace with clean commas/spaces so every word pops one-by-one). `bounce/tools/post.py` auto-scales long tokens inside an `86%` safe width margin, and `bounce/tools/story_render.py` strips stray `—`/`–` and clears stale captions during silent cinematic holds.

## Audio & Music
- **No background music by default (`"music_db": 120` in `settings.json`).** The creator overlays their own music track in post-production. Export clean **Voiceover + Foley + Action/Horror SFX** with digital-zero music (`bed_rms_db: -180.0`) unless the user explicitly asks to include music.

## Visual Quality, Lighting & 3rd-Party CC0 Assets
- **Fresh, Alive Environments & Painterly Skyboxes (Gelo Stories / `VTJLSVSIfkQ` standard — NEVER dead black voids or recycled templates):**
  - Never default to `school_hall` corridors or boulder-throwing monsters when a story calls for fresh settings. Build bespoke, richly dressed sets with spatial landmarks (e.g., `rainy_bridge` with Town Clock Tower, pastel houses, flower planters, warm lanterns; `quiet_hospital_room` with glowing ECG monitor, starry night window, IV stand, bedside lamp).
  - Never render night scenes as pitch-black empty voids. Use vibrant, readable skyboxes: `day` (crisp cerulean + clouds), `dusk` (golden-peach sunset), and `starry_night` (luminous twilight indigo-blue gradient + stars + readable ambient fill).
- **Commercial-use Royalty-Free (CC0) 3rd-Party Models ONLY — NEVER source from Quaternius:**
  - User explicitly dislikes Quaternius models. Source only from **commercial-use royalty-free CC0** sources such as **KayKit**, **Kenney**, or custom sculpted Blender sets/props, and **render a visual preview for user approval before staging**.
  - Approved CC0 environments: `rainy_bridge`, `quiet_hospital_room`, `assets/gltf/battlegrounds/` (Kenney), `assets/gltf/town/` (Kenney).
  - Approved CC0 boss model (non-Quaternius): KayKit CC0 `assets/gltf/kaykit_boss_cc0/Skeleton_Warrior.glb` (`kaykit_titan`).

## Anime Battle Choreography & High-Quality VFX
- **Non-stop fluid combat (Moon Animator style — zero static "slide-transition" standing frames):**
  - Use continuous multi-hit combat verbs (`combo_clash` 4-hit ground+mid-air duel, `combo_flurry` `katana`/`axe`/`claymore`, `slash`, `parry`, `knockback`, `sky_charge`) with anticipation, 1.5-frame strikes, hit-stop, and follow-through.
  - Pair strikes with sleek 7-frame pop-in/vanish curved crescent slash ribbons (`vfx_slash_cyan`, `vfx_slash_crimson`, `vfx_slash_gold`), exploding `vfx_ground_debris`, `vfx_sword_shatter`, `vfx_charge_orb`, and `vfx_sky_beam`.
  - **Flying / sky attacks:** always use exact unsprung vertical motion (`jump._zch(a)` in `sky_charge`, never sprung `root.z` hover which causes wobbly "dancing"), never place glowing floor rings under flying characters, and pair with `sky_pan` (delayed ground hold → smooth upward pan into the sky).
- **Catastrophic attacks must look nuclear and terrifying:** use `vfx_nuke_explosion` (56-stud boiling magma/plasma fireball orb + 125-stud molten-backlit volcanic mushroom cloud + expanding Fresnel Mach shockwave dome + white Wilson condensation collar + 180kW flash light) framed from a dramatic low-medium skyline angle (`height: "chest"`, `battlegrounds_aerial`) with a 2-shot tight eruption → outside-city-bounds `zoom_out` (never a thin beam pillar or tiny top-down bird's-eye view).
- **Staged Boss-Tier Portal Buildup (never instant 1-frame pop-in):** always build dread in 4 stages:
  1. Crowd frozen in silence / ominous sky
  2. Jagged glowing dimensional crack slicing open the empty sky (`vfx_sky_rift`) + tight crackling push-in
  3. Smooth portal expansion (`sky_raid_portal` tearing open `0.04 → 2.15` over `1.55s`)
  4. Colossal boss emerging forward out of the portal core (`walk` + `z_keys` + `scale_keys`) → hero weapon lock → dead-center symmetrical dread zoom (`az: 0`, `crash_amount: 0.40`).

## Character Faces, Lively Animation & Camera Framing
- **Expressive Anime-Roblox Faces ONLY (NEVER dead wide-eyed idle stares):**
  - Always use the upgraded expressive face set in `assets/generated/faces/` (`idle_calm`, `sad_soft`, `teary_eyes`, `cry_real`, `sob_real`, `worried_real`, `scared_real`, `scream_real`, `shock_real`, `smug_anime`, `evil_anime`, `pain_real`, `violet_glow`) via beat-level `"faces": {...}` AND `"crowd_faces": [...]` so neither main actors nor background extras revert to blank wide-eyed defaults.
  - Avoid `do: "shock"` when a custom crying/sobbing face is wanted (use `do: "pose"` + `do: "face"` so the face isn't overwritten by the old `shock.png`).
- **Pull the Camera Back (Wide / Medium-Wide Full-Body Default — NOT overly zoomed in):**
  - Keep ~80–85% of shots `wide` or `medium` showing characters at **35–55% frame height** with sky, ground, props, and landmarks visible around them. Save `close` shots strictly for 1–2 devastating emotional punches.
- **Lively Physical Animation in Every Cut (Zero Stiff Statues):**
  - Every 1.5–2.5s shot must feature real physical body language (walking/recoiling, hunching on a bench, leaning over a bed, reaching out, collapsing, turning heads, gesturing) — never static standing characters reciting voiceover.
- **No clipping, obstructed faces, or back-of-head shots:** run `py -3.12 make_video.py check <name>` and confirm **`0 problem(s)`** before rendering. Always visually inspect every preview contact sheet before running `final`.

## Reference Clips
- **Anime Battlegrounds / Power Fantasy:** `examples/f_rank_stick/plan.json` (and `examples/f_rank_stick/script.txt`) — multi-hit combos, CC0 weapons, sky beam + nuclear explosion zoom-out, 4-stage Boss-Tier portal buildup, clean auto-fit captions.
- **Horror / Supernatural:** `examples/horror_zero_card/plan.json` (and `examples/horror_zero_card/script.txt`) — horror pacing, dark fog, dynamic VFX, vignette/flashes, and cliffhanger staging.
