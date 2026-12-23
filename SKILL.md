---
name: kyrgyzcombat-reels
description: >-
  Create high-retention 9:16 vertical Instagram Reels for Kyrgyz military,
  special forces, defense technology, and patriotic combat channels (modeled on
  @kyrgyzcombat). Handles real footage upgrades, hybrid real+AI edits, and full
  AI-generated tactical documentary/hype Reels with unified cinematic color
  grading, Instagram safe-zone HUD & glassmorphism cards, crisp Kyrgyz Cyrillic
  typography (Ө/Ү/Ң), tactical SFX, -14 LUFS audio mixing, visual QA sheets,
  and viral Kyrgyz captions/hashtags. Use whenever the user asks to make a
  Kyrgyz military Reel, special forces showcase, army hype edit, tactical
  explainer, or combat channel video.
metadata:
  version: "1.0.0"
---

# KyrgyzCombat Reels Studio

Build broadcast-grade **1080×1920 (9:16), 30 fps, −14 LUFS** vertical Instagram Reels tailored for Kyrgyz military & special forces audiences (`@kyrgyzcombat`).

## Core Rules (Data-Backed from @kyrgyzcombat Audit)

Never violate these rules — they separate 30K–45K view Reels from 3K flops:

1. **Strict 9:16 Vertical Only (1080×1920, 30fps)**: NEVER export 16:9 horizontal for Reels and NEVER double-pillarbox vertical clips inside a horizontal canvas. `render_reel.py` auto-fills 9:16 cleanly for every clip and photo.
2. **0–2 Second Action Hook**: NEVER start on a static dark title slide. Frame 0 opens on moving footage (or Ken Burns motion) with a 3–5 word bold Kyrgyz hook slamming in at `t = 0.15s` + bass impact SFX.
3. **Instagram Reels Safe Zones**: Keep all text, cards, and badges strictly inside:
   - Top margin `>= 170 px` (below IG camera/header)
   - Bottom margin `>= 420 px` (above IG handle/caption/audio bar)
   - Right margin `>= 150 px` (left of Like/Comment/Share buttons)
4. **Mobile-First Kyrgyz Typography**: Minimum `32px` for card bullets, `44px+` for headers, `64px+` for hooks. Always verify Kyrgyz Cyrillic letters (`Ө, ө, Ү, ү, Ң, ң`) render cleanly (no boxes/missing glyphs). Max **2–3 short lines per card** — never walls of text.
5. **Sweet-Spot Duration (20–42 seconds)**: Cut every **2.0–4.0 seconds**, accelerating to **1.0–1.5s** cuts on the music drop. Avoid slow 65s+ slideshows.
6. **Unified Cinematic Grade + Tactical SFX**: Always grade all clips with one LUT preset (`tactical-dark`, `mountain-steel`, `desert-gold`, `night-ops`) so mixed phone/ministry/AI clips look like one film, and layer synchronized SFX (`hit`, `riser`, `bass_drop`, `whoosh`, `ui_click`) over music normalized to **−14 LUFS**.
7. **Always Deliver Caption + Verified Hashtags**: Never leave the caption blank and never use misspelled tags like `#кырыгзстан`. Include a comment-bait question in Kyrgyz (unit comparisons regularly earn 70–124 comments).

## Supported Production Modes

Ask or infer which mode fits the user's inputs:

- **Mode A — Real Footage Upgrade (Fastest & Highest Trust)**: User provides raw Kyrgyz military video clips, photos, and/or unit emblem PNGs. We trim the best action moments, unify color grading, add animated HUD + glassmorphism Kyrgyz info cards, tactical SFX, music, and patriotic outro.
- **Mode B — Hybrid Real + AI (Best Overall Quality)**: Combine user's real clips with 1–2 bespoke AI hero shots (e.g., Tien Shan helicopter gorge flythrough, night-ops FPV drone, clean unit crest) and AI-generated komuz + war-drum music.
- **Mode C — Full AI Production (Zero Footage Needed)**: Generate 3–5 native 9:16 AI video clips (via Monid `kling-2.5-turbo-t2v` / `wan3.0` / `seedance`, or Bailian `wan3.0-video-prime` / `happyhorse`), bespoke music (`elevenlabs /v1/music`), and emblems, then assemble through `render_reel.py`.

## Workflow

### Step 1: Plan the Concept & Script (Before Rendering)
Pick one of the 4 proven channel formats (see [profile_audit.md](./references/profile_audit.md)):
1. **Unit Spotlight / Comparison** (`«ИЛБИРС» vs «ПАНТЕРА»`, `«СКОРПИОН» & «БӨРҮ»`) — 24–38s, highest comments & saves.
2. **Defense Tech / Drone Explainer** (FPV drones, night vision, mountain gear) — 22–32s, high shares.
3. **Tactical Hype / Quote Edit** (fast cuts + speed punch + powerful Kyrgyz motto) — 15–22s, highest replay rate.
4. **Historical / Oath / Patriotism Micro-Doc** (Batken, mountain patrol, soldier's oath) — 25–40s.

Write a tight shot-by-shot table (6–10 shots, 20–40s total) with exact Kyrgyz text (proofread `Ө, Ү, Ң`, keep every card to 1 bold title + 2 crisp bullets).

### Step 2: Gather or Generate Assets
- If the user supplied clips/photos/emblems, inspect them with `ffprobe` and check orientation/duration.
- If AI visuals or music are needed, use prompts from [ai_prompts.md](./references/ai_prompts.md):
  - **Video (9:16)**: Prefer Monid (`kling /v1/video/kling-2.5-turbo-t2v` at `720p`, `9:16`, `5s` — ~$0.21/clip; or `alibaba /v1/video/wan3.0` for complex scenes) or Bailian (`bl video generate`). Always request `"no text, no watermarks"`.
  - **Music**: Monid `elevenlabs /v1/music` (`model_id: "music_v2"`, `force_instrumental: true`, `music_length_ms` matching video + 2000ms — ~$0.065 for 26s) for custom Kyrgyz komuz + war-drums + modern tactical drop.
  - **Unit Emblems / Hero Stills**: Generate on pure black `#000000` background with zero embedded text so circular emblem masking is razor-clean.

### Step 3: Write `project.json` Storyboard
Create a workspace folder (e.g., `./reel_<slug>/`) and write `project.json` following [storyboard_schema.md](./references/storyboard_schema.md) (see worked template [ilbirs_sample.json](./examples/ilbirs_sample.json)).

Key fields:
- `grade`: `"tactical-dark"` | `"mountain-steel"` | `"desert-gold"` | `"night-ops"`
- `handle`: `"@KyrgyzCombat"`
- `emblem`: path to square emblem PNG (optional)
- `music`: path to background MP3/WAV (optional — if omitted, `audio_engine.py` synthesizes a dark tactical war-drum + sub-bass bed!)
- `voiceover`: path to optional Kyrgyz/Russian narration MP3/WAV (auto-ducks music)
- `shots`: list of shot objects (`type`: `"clip"` | `"image"` | `"outro"`, `duration`, `transition`, `hook` / `card` / `quote`, `chapter`, `telemetry`, `sfx`)

### Step 4: Render Video + Tactical Audio
Locate this skill directory (`SKILL_DIR`) and run:

```bash
# 1. Build tactical SFX + mixed -14 LUFS master audio
python3 "$SKILL_DIR/scripts/audio_engine.py" project.json --out work/master_audio.wav

# 2. Render 1080x1920 30fps graded video with HUD, typography, transitions & audio
python3 "$SKILL_DIR/scripts/render_reel.py" project.json --audio work/master_audio.wav --out out/final_reel.mp4
```

### Step 5: Mandatory Visual & Technical QA
ALWAYS inspect the output before delivering to the user:

```bash
python3 "$SKILL_DIR/scripts/qa_check.py" out/final_reel.mp4 --out out/qa_sheet.jpg --safe-zone
```

Read `out/qa_sheet.jpg` with your image viewer and verify:
- Resolution is `1080x1920`, `30 fps`, audio loudness near `-14 LUFS`.
- ZERO text or cards cross the red Instagram Reels unsafe zones (bottom 420px, right 150px, top 160px).
- All Kyrgyz letters (`Ө, Ү, Ң`) are sharp, properly spelled, and readable at thumbnail scale.
- No black frames, awkward crops, or AI artifacts (extra limbs, distorted rifles, gibberish text).

If anything looks off, tweak `project.json` and re-render before delivering.

### Step 6: Deliver Video + Viral Post Package
Deliver the finished MP4 alongside a ready-to-paste Instagram post package using [captions_hashtags.md](./references/captions_hashtags.md):
- **Kyrgyz Caption** (2–3 punchy lines + comment-driving question)
- **Verified Hashtags** (8–12 clean tags, zero typos)
- **Suggested Cover Frame Timestamp** (pick the sharpest, highest-contrast action frame!)
- **Posting Tip** (best time for Kyrgyzstan audience: 18:00–21:30 KGT / UTC+6)

## Prerequisites (Beginner-Friendly)
Only 3 standard tools are required — no Node/React/Remotion needed:
- **Python 3.9+** with `Pillow` and `numpy` (`pip install pillow numpy`)
- **FFmpeg** (`ffmpeg` and `ffprobe` on PATH)
- *(Optional)* **Monid CLI** (`@monid-ai/cli`) or **Bailian CLI** (`bl`) if generating AI clips/music from scratch.
