# Production Preferences & What Works

Read this file before staging or rendering any new video.

## Audio & Music
- **No background music by default (`"music_db": 120` in `settings.json`).** The creator overlays their own music track in post-production. Export clean **Voiceover + Foley + Horror/Action SFX** with digital-zero music (`bed_rms_db: -180.0`) unless the user explicitly asks to include music.

## Visual Quality & Assets
- **Use sculpted CC0 `.glb` models, not blocky primitives**, for monsters, buildings, trees, streetlamps, fences, and boulders. Reusable CC0 assets are stored in `assets/gltf/town/` and `assets/gltf/shadow_giant/`.
- **Horror / dark stories should look scary, never bright or cheerful:** use `dark_fog`, `twilight_fog`, or `mono_fog` looks, apocalyptic crimson/purple/black sky gradients for aerial/horizon shots (`city_aerial_fog`), and subtle dark horror `vignette` + white/crimson `flashes` in `plan.json`.
- **Dynamic, moving VFX & atmosphere:** power effects (`vfx_fire_pillar`, `vfx_speed_trail`, `vfx_lightning_strike`), teleport smoke (`vfx_teleport_smoke`), impact dust (`vfx_impact_dust`), and drifting `fog_bank` layers must animate smoothly every frame — never static floating shapes.
- **Background threats must move and face the camera:** horizon giants/silhouettes should march forward (never T-posed or frozen) with centered glowing eyes facing the viewer.

## Character Faces & Emotions
- **Faces must strictly match the script emotion** (e.g., `sad`/`teary`/`sob`/`cry` when mocked or terrified, `sleep` when the script says eyes closed, `terror`/`scream` in danger, `evil`/`grin`/`smug` for bullies or smug reveals).
- **Only use valid face PNGs from `assets/generated/faces/`** (invalid names silently fall back to the happy default):
  `angry`, `blank`, `blushing`, `cry`, `dizzy`, `evil`, `furious`, `grin`, `happy`, `joy`, `love`, `neutral`, `pain`, `sad`, `scream`, `shock`, `sleep`, `smug`, `sob`, `sus`, `swirl_glasses`, `talk`, `teary`, `terror`, `violet_eyes`, `worried`.

## Camera, Framing & Staging Rules
- **Fast pacing:** keep shots `<= 2.5s` (max `3s`), mixing `wide`, `medium`, `close`, `ots`, `dutch`, `whip`, `crash`, and `shake` camera modifiers.
- **No clipping or obstructed props:**
  - Falling hazards (like boulders) and reaching giant hands must stop with visible clearance above the character's head/card — never intersecting their skull or covering readable cards.
  - Tall monsters revealing a power/card above their head must be framed **bust-up** (chest/shoulders + face + card clearly centered directly above their head), not cropped to just the scalp or with the card floating behind them.
  - During time-freeze beats, frozen monsters must actually stay frozen (`:frozen` statue mode) until time resumes or they teleport.
- **Thriller teleport & cliffhanger choreography:** show the threat vanish (with smoke), cut to the protagonist's close-up with a hint of the threat behind them, pull back to reveal the threat towering directly behind them, pan up to its smiling face + fading-in card (`fade_in`), and end on a dramatic reaching-hand cliffhanger cut right before contact.

## Reference Clip
- `examples/horror_zero_card/plan.json` (and `examples/horror_zero_card/script.txt`) is the gold-standard reference for horror pacing, camera modifiers, dynamic VFX, vignette/flashes, and cliffhanger staging.
