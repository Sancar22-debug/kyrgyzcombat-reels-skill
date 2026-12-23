# KyrgyzCombat Reels — Antigravity AI Video Skill 🇰🇬⚔️

A ready-to-use **Google Antigravity Skill** designed to upgrade `@kyrgyzcombat` (and any Kyrgyz military / tactical / patriotic Instagram Reels channel) to broadcast-grade **1080×1920 (9:16)** vertical short-form video quality.

Built from a deep analysis of `@kyrgyzcombat`'s real Reels performance (comparing 4K-view flops vs 30K–45K-view winners), this skill gives Antigravity a complete, zero-headache production engine using **Python + Pillow + NumPy + FFmpeg** (plus optional AI video/music generation via Monid or Bailian).

---

## What It Fixes Automatically

| Common Beginner Mistake | What This Skill Does Instead |
| --- | --- |
| 16:9 horizontal video or double-pillarboxed clips on Reels | Enforces strict **1080×1920 (9:16) 30fps** with smart full-bleed framing |
| Static dark title screen in first 2 seconds | Opens **instantly on moving action footage** + kinetic Kyrgyz hook + bass hit |
| Tiny text or cards covered by Instagram UI buttons | Enforces **Instagram Reels Safe Zones** + large mobile-ready Cyrillic (`Ө, Ү, Ң`) typography |
| Mixed raw phone & AI clips with mismatched lighting | Unifies all shots with **cinematic military color grading** (`tactical-dark`, `mountain-steel`, `desert-gold`, `night-ops`) + film grain + vignette |
| Silent cuts with only flat background music | Synthesizes & syncs **tactical SFX** (sub-bass drops, risers, whooshes, HUD clicks, war-drum hits) + **−14 LUFS** broadcast loudness |
| Empty captions or misspelled hashtags (`#кырыгзстан`) | Generates high-engagement **Kyrgyz captions, comment hooks, and clean hashtags** |

---

## 1-Command Install for Antigravity

### Global install (works in every Antigravity session)

```bash
git clone https://github.com/Sancar22-debug/kyrgyzcombat-reels-skill ~/.gemini/config/skills/kyrgyzcombat-reels
```

### Or inside a single project workspace

```bash
git clone https://github.com/Sancar22-debug/kyrgyzcombat-reels-skill .agents/skills/kyrgyzcombat-reels
```

### Install minimal dependencies (once)

```bash
pip install pillow numpy
# Ensure ffmpeg is installed:
# Ubuntu/Debian: sudo apt install ffmpeg
# Arch Linux:    sudo pacman -S ffmpeg
# macOS:         brew install ffmpeg
# Windows:       winget install Gyan.FFmpeg
```

*(Optional)* For AI-generated video clips & custom Kyrgyz komuz/orchestral music, install Monid CLI:
```bash
npm install -g @monid-ai/cli@latest
monid setup --client antigravity
monid keys add -k <YOUR_MONID_KEY> -l main
```

---

## How to Use in Antigravity (Кыргызча / Русский / English)

Just open Antigravity and ask naturally:

- **Кыргызча (өзүңдүн видеолоруң менен):**
  > *"Бул папкадагы видеолордон «Илбирс» жана «Пантера» тууралуу 30 секунддук сапаттуу Reels жасап бер."*
- **Кыргызча (нөлдөн AI менен):**
  > *"Кыргызстандын тоолуу атайын күчтөрү жөнүндө 25 секунддук күчтүү AI Reels жаса, музыкасы жана Кыргызча жазуулары менен."*
- **Русский:**
  > *"Сделай динамичный вертикальный Reels 9:16 про спецназ «Скорпион» и «Бөрү» на кыргызском языке с HUD-карточками, звуковыми эффектами и готовым описанием."*
- **English:**
  > *"Create a 25-second 9:16 KyrgyzCombat Reel showcasing Kyrgyzstan's mountain special forces with tactical HUD cards, synced SFX, and Kyrgyz captions."*

Antigravity will automatically activate `kyrgyzcombat-reels`, plan the storyboard, render the MP4, verify safe zones with `qa_check.py`, and give you the finished Reel + ready-to-paste caption & hashtags.

---

## Repository Contents

- [`SKILL.md`](./SKILL.md) — Main Antigravity skill instructions & workflow
- [`scripts/render_reel.py`](./scripts/render_reel.py) — 1080×1920 tactical video compositor (color grading, Ken Burns, frosted glass HUD, Kyrgyz typography, transitions, Kyrgyz flag outro)
- [`scripts/audio_engine.py`](./scripts/audio_engine.py) — Procedural tactical SFX synthesizer + music/VO/SFX mixer with −14 LUFS normalization
- [`scripts/qa_check.py`](./scripts/qa_check.py) — Visual 4×3 QA contact sheet generator with Instagram Reels safe-zone overlay + technical audit
- [`references/profile_audit.md`](./references/profile_audit.md) — Data-backed audit of `@kyrgyzcombat`
- [`references/ai_prompts.md`](./references/ai_prompts.md) — Curated AI video, image & music prompts for Kyrgyz military aesthetics
- [`references/captions_hashtags.md`](./references/captions_hashtags.md) — Viral Kyrgyz caption templates & verified hashtags
- [`references/storyboard_schema.md`](./references/storyboard_schema.md) — JSON storyboard reference for `render_reel.py`
- [`examples/ilbirs_sample.json`](./examples/ilbirs_sample.json) — Complete worked storyboard example

## License

MIT
