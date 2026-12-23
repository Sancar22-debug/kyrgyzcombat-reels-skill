# Storyboard JSON Schema (`project.json`)

Input specification for `scripts/render_reel.py` and `scripts/audio_engine.py`.

```json
{
  "title": "ИЛБИРС — Тоодогу көзгө көрүнбөгөн күч",
  "handle": "@KyrgyzCombat",
  "fps": 30,
  "width": 1080,
  "height": 1920,
  "grade": "tactical-dark",
  "grain": 0.035,
  "show_progress_bar": true,
  "show_reticle": true,
  "emblem": "./assets/ilbirs_emblem.png",
  "music": "./assets/music.mp3",
  "music_volume": 0.85,
  "sfx_volume": 0.78,
  "voiceover": null,
  "shots": [
    {
      "type": "clip",
      "src": "./assets/clip1.mp4",
      "start": 0.0,
      "duration": 3.5,
      "speed": 1.0,
      "zoom_start": 1.0,
      "zoom_end": 1.07,
      "chapter": "01 / «ИЛБИРС»",
      "telemetry": "42.87°N 74.59°E  •  ALT 3850M",
      "transition": "none",
      "shake": 0.45,
      "hook": {
        "kicker": "КЫРГЫЗСТАНДЫН АТАЙЫН КҮЧТӨРҮ",
        "headline": "ТООДОГУ КӨЗГӨ\nКӨРҮНБӨГӨН КҮЧ",
        "accent_word": "КҮЧ",
        "enter_sec": 0.12
      },
      "sfx": [
        {"at": 0.12, "type": "hit", "gain": 0.95},
        {"at": 2.9, "type": "whoosh", "gain": 0.65}
      ]
    },
    {
      "type": "image",
      "src": "./assets/drone_ops.png",
      "duration": 4.0,
      "zoom_start": 1.02,
      "zoom_end": 1.14,
      "pan_x": 0.02,
      "pan_y": -0.02,
      "chapter": "04 / ТЕХНОЛОГИЯ",
      "telemetry": "FPV RECON  •  NIGHT OPS",
      "transition": "scan_wipe",
      "card": {
        "title": "ЗАМАНБАП ТЕХНОЛОГИЯ",
        "bullets": [
          "Дрон чалгындоо жана түнкү оптика",
          "Тоо шартында жогорку тактык"
        ],
        "enter_sec": 0.25
      },
      "sfx": [
        {"at": 0.0, "type": "whoosh", "gain": 0.7},
        {"at": 0.25, "type": "ui_click", "gain": 0.6}
      ]
    },
    {
      "type": "clip",
      "src": "./assets/clip3.mp4",
      "start": 1.0,
      "duration": 3.5,
      "transition": "whip_flash",
      "chapter": "«ИЛБИРС»",
      "quote": {
        "line1": "ТООДОЙ БЕКЕМ БОЛСОҢ —",
        "line2": "МЕКЕН ДА ТЫНЧ БОЛОТ.",
        "highlight": "МЕКЕН ДА ТЫНЧ БОЛОТ.",
        "enter_sec": 0.18
      },
      "sfx": [
        {"at": 0.0, "type": "bass_drop", "gain": 1.0}
      ]
    },
    {
      "type": "outro",
      "duration": 4.0,
      "transition": "crossfade",
      "flag": true,
      "emblem": "./assets/ilbirs_emblem.png",
      "subtitle": "КЫРГЫЗСТАНДЫН АТАЙЫН КҮЧТӨРҮ",
      "motto": "БИР ЭЛ • БИР КҮЧ • БИР МЕКЕН",
      "cta": "КИЙИНКИ РОЛИК КАЙСЫ БӨЛҮК ЖӨНҮНДӨ БОЛСУН?",
      "handle": "@KyrgyzCombat",
      "sfx": [
        {"at": 0.0, "type": "hit", "gain": 0.85},
        {"at": 0.2, "type": "drone_amb", "gain": 0.5}
      ]
    }
  ]
}
```

## Color Grade Presets (`grade`)
- `tactical-dark` (default): Deep obsidian shadows, crisp steel-teal mids, warm amber-gold highlights, strong military film contrast.
- `mountain-steel`: Cool alpine blue-slate tone with crisp snow contrast (best for Tien Shan snow/helicopter shots).
- `desert-gold`: Warm dusty amber highlights with dark olive shadows (best for Batken / dry range footage).
- `night-ops`: High-contrast dark navy/emerald low-light look (best for night fire / FPV drones).

## Transitions (`transition`)
- `none`: Hard cut.
- `hard_punch`: Hard cut with 6-frame zoom punch (great for beat hits).
- `whip_flash`: 6-frame bright golden-white flash + scale kick (great for climax/drop).
- `crossfade`: Smooth 10-frame dissolve.
- `scan_wipe`: 8-frame tactical gold laser scanline sweep.

## Built-In Procedural SFX (`sfx[].type`)
- `hit`: Heavy cinematic war-drum + metallic impact.
- `bass_drop`: Deep sub-bass drop (62Hz → 26Hz) with punch transient.
- `riser`: 1.6s tension sweep leading into a cut or drop.
- `whoosh`: Crisp stereo whip-whoosh for transitions.
- `ui_click`: Short tactical radar double-beep for HUD card entry.
- `drone_amb`: 3.5s dark low-frequency atmospheric pad for outro.
