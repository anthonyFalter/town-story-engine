# Production Preferences & What Works

Read this file before staging or rendering any new video.

## Workflow & Pacing
- **Plan first on major changes, and always render a fast `preview` (`540x960`) before `final` (`1080x1920`).** Visually inspect the preview contact sheets and get user approval before running the long final render.
- **Natural 1.00× narrator pacing (never rushed):** avoid crushing all pauses down to `0.22s` or speeding up the voice with `atempo` when the story has big action/reveal beats. Use natural `1.00×` speed (`max_pause ~0.45s`) with balanced dramatic silence holds for explosions and reveals — but keep ending gaps crisp (~`0.45–0.55s` added, never `1.5–2.0s` dead air that feels like a false cliffhanger).
- **Clean captions (zero em-dashes, zero edge overflow):** never leave joined em-dashes (`—`) in `script.txt` or `plan.json` (replace with clean commas/spaces so every word pops one-by-one). `bounce/tools/post.py` auto-scales long tokens (e.g., `TRIPLE-QUESTION-MARK`, `WORLD-EATER`) inside an `86%` safe width margin, and `bounce/tools/story_render.py` strips stray `—`/`–` and clears stale captions during silent cinematic holds.

## Audio & Music
- **No background music by default (`"music_db": 120` in `settings.json`).** The creator overlays their own music track in post-production. Export clean **Voiceover + Foley + Action/Horror SFX** with digital-zero music (`bed_rms_db: -180.0`) unless the user explicitly asks to include music.

## Visual Quality, Lighting & 3rd-Party CC0 Assets
- **Clean, crisp Roblox Studio look (Disnats Official style — no bloom washout):** keep environments bright/readable with distinct sets per scene (never reuse one static environment for the entire video). Keep neon bloom low (`0.08`, threshold `1.80` in `battlegrounds_neon`) and never overwrite textured `.glb` models with flat neon emission.
- **Real 3rd-party royalty-free (CC0) 3D models — never blocky primitive weapons or cartoon monsters:**
  - Always source commercial-use CC0 `.glb`/`.gltf` models (Quaternius, KayKit, Kenney) and **render a visual catalog preview for user approval before staging**.
  - Approved CC0 weapons (`assets/gltf/weapons_cc0_candidates/` & `assets/gltf/stick_cc0_candidates/`): `wooden_stick` (KayKit crooked stick), `lightning_katana` (Quaternius Sword_2), `dragon_axe` (Quaternius Axe_Double_Golden), `mythic_greatsword` (Quaternius Claymore), `world_eater_blade` (Quaternius Sword_Golden), with R6 hand grip `hold_rot=(-68.0, 0.0, 0.0)`.
  - Approved CC0 environments: `assets/gltf/battlegrounds/` (Kenney City Commercial skyscrapers for `battlegrounds_city` & `battlegrounds_aerial`), `assets/gltf/town/`, `assets/gltf/shadow_giant/`, `assets/gltf/arena/`.
- **Horror / dark stories should look scary, never bright or cheerful:** use `dark_fog`, `twilight_fog`, `mono_fog`, or `arena_dark` looks, subtle dark `vignette`, and white/gold/crimson `flashes` in `plan.json`.
- **Colossal, genuinely terrifying bosses:** raid bosses and monsters must feel massive and frightening (e.g., 38-stud pitch-black obsidian horned Void Titan `raid_boss` on sculpted `zombie_colossus.glb` with crimson-veined horns, burning pinpoint eyes, and razor-fanged jaw — never tiny or cartoonish).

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

## Character Faces & Emotions
- **Faces must strictly match the script emotion** (e.g., `sad`/`teary`/`sob`/`cry` when mocked or terrified, `sleep` when eyes closed, `terror`/`scream` in danger, `evil`/`grin`/`smug` for bullies or smug reveals).
- **Only use valid face PNGs from `assets/generated/faces/`** (invalid names silently fall back to the happy default):
  `angry`, `blank`, `blushing`, `cry`, `dizzy`, `evil`, `furious`, `grin`, `happy`, `joy`, `love`, `neutral`, `pain`, `sad`, `scream`, `shock`, `sleep`, `smug`, `sob`, `sus`, `swirl_glasses`, `talk`, `teary`, `terror`, `violet_eyes`, `worried`.

## Camera, Framing & Staging Rules
- **Dynamic camera work:** keep shots `<= 2.5s` (max `3s`), mixing `wide`, `medium`, `close`, `ots`, `dutch`, `whip`, `crash`, `punch`, `kick`, `shake`, `sky_pan`, and `zoom_out`.
- **No clipping, obstructed faces, or back-of-head shots:** run `py -3.12 make_video.py check <name>` and confirm **`0 problem(s)`** before rendering. Always check contact sheets for raised arms/weapons blocking faces or lingering VFX obscuring the sky.

## Reference Clips
- **Anime Battlegrounds / Power Fantasy:** `examples/f_rank_stick/plan.json` (and `examples/f_rank_stick/script.txt`) — multi-hit combos, CC0 weapons, sky beam + nuclear explosion zoom-out, 4-stage Boss-Tier portal buildup, clean auto-fit captions.
- **Horror / Supernatural:** `examples/horror_zero_card/plan.json` (and `examples/horror_zero_card/script.txt`) — horror pacing, dark fog, dynamic VFX, vignette/flashes, and cliffhanger staging.
