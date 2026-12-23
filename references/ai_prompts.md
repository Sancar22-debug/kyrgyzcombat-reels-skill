# AI Prompt Cookbook for KyrgyzCombat Reels

Battle-tested prompts for generating photorealistic, culturally authentic Kyrgyz military visuals and music without generic "AI slop" look.

## Golden Rules for Military AI Video Prompts
1. **Always specify `9:16 vertical` + `documentary cinematography`** — avoids glossy video-game / plastic CGI look.
2. **Anchor the geography**: Mention *"Tien Shan mountains, Kyrgyzstan"*, *"rugged Central Asian high-altitude rocky ridge"*, *"snow-capped alpine gorge"*, *"arid Batken mountain plateau"*.
3. **Anchor authentic gear**: *"Central Asian mountain special forces soldier"*, *"modern multicam camouflage uniform"*, *"ballistic helmet with NVG mount"*, *"tactical goggles and dark neck gaiter"*, *"Mi-8 military transport helicopter"*.
4. **NEVER ask AI video models to render text or Kyrgyz flags in small moving details** — AI garbles Cyrillic letters and flag emblems! Instead, add `"no text, no watermarks, no logos"` to every prompt, and let `render_reel.py` overlay razor-sharp vector Kyrgyz flags, emblems, and Kyrgyz Cyrillic typography!
5. **One clear camera move + one clear subject action per 5-second clip** — overloading prompts causes morphing rifles and extra limbs.

---

## Ready-to-Use Video Prompts (9:16, 5s)

### 1. Hook — Lone Mountain Operator (Golden Hour)
```text
Cinematic 9:16 vertical documentary footage of a Central Asian Kyrgyz mountain special forces soldier in modern multicam tactical gear, ballistic helmet with night vision mount, tactical sunglasses and dark neck gaiter, standing resolute on a dramatic snow-dusted Tien Shan mountain ridge at golden hour. Cold alpine mist and fine dust drifting in the wind, slow confident dolly-in camera movement, shallow depth of field, 35mm film cinematography, hyper-realistic natural lighting, no text, no watermarks.
```

### 2. Helicopter High-Altitude Gorge Insertion
```text
Cinematic 9:16 vertical military documentary footage of a dark olive Mi-8 military transport helicopter flying low through a dramatic steep rocky Tien Shan mountain gorge in Kyrgyzstan, snow-capped peaks towering in the background, rotor wash kicking up swirling alpine mist and dust in crisp morning light. Handheld telephoto tracking shot, dramatic atmosphere, photorealistic 4K film look, no text, no watermarks.
```

### 3. Mountain Squad Tactical Patrol
```text
Cinematic 9:16 vertical tactical documentary footage of three Central Asian mountain special forces soldiers in modern multicam uniforms, plate carriers and helmets advancing steadily in tactical patrol formation along a rocky high-altitude mountain ridge at dusk. Golden low sun rim-lighting dust in the air, dramatic camera tracking alongside the squad, gritty realistic military cinematography, sharp focus, no text, no watermarks.
```

### 4. Night-Ops FPV Drone Launch
```text
Cinematic 9:16 vertical documentary shot at twilight blue-hour of a Central Asian special forces FPV drone operator in multicam uniform and tactical FPV goggles on a misty mountain ridge, launching a sleek black reconnaissance quadcopter drone that rises swiftly into the dark alpine sky with tiny green navigation LEDs. Atmospheric fog, moody cold steel-blue lighting with subtle amber horizon glow, 35mm film look, no text, no watermarks.
```

### 5. Winter Alpine Snow-Camo Sniper / Recon
```text
Cinematic 9:16 vertical documentary close-to-medium shot of a Kyrgyz winter mountain reconnaissance soldier wearing white snow-camouflage overgarment and dark ski goggles lying still on a snowy Tien Shan ridge, freezing breath vapor drifting slowly in crisp sub-zero sunlight, subtle slow camera push-in, ultra-photorealistic documentary footage, no text, no watermarks.
```

---

## Unit Emblem Image Prompt (1:1 Square, Clean Masking)
```text
A fierce, ultra-crisp modern military special forces unit emblem featuring a stylized [ANIMAL: snow leopard / wolf / scorpion / panther] head inside a dark metallic charcoal and brushed gold circular tactical shield with subtle geometric mountain peaks behind it. Clean vector-like military insignia aesthetic, bold high-contrast gold and silver trim, NO text or letters at all, perfectly centered circular crest on solid pure black #000000 background.
```

---

## Custom Kyrgyz Military Music Prompts (ElevenLabs Music v2 via Monid)

### Epic Komuz + War Drums + Modern Tactical Drop (26s)
```bash
monid run -p elevenlabs -e /v1/music -i '{
  "prompt": "Epic modern Kyrgyz military cinematic instrumental track: opens with haunting fast traditional Kyrgyz komuz plucked strings and deep taiko war drums building tension from 0 to 10 seconds, rises with dramatic orchestral brass and sub-bass riser from 10 to 14 seconds, then explodes into a powerful modern tactical trap-orchestral bass drop with driving war percussion, heroic strings, and aggressive komuz motif from 14 to 26 seconds. Clean studio mastering, high energy, heroic, instrumental only.",
  "music_length_ms": 26000,
  "model_id": "music_v2",
  "force_instrumental": true
}' -w 90 -o work/music.json
```

### Fast 18s Hype Edit (Dark Phonk + Percussion)
```bash
monid run -p elevenlabs -e /v1/music -i '{
  "prompt": "Aggressive tactical military edit instrumental: tight ominous war percussion and cinematic riser from 0 to 4 seconds, then heavy sub-bass dark phonk and orchestral brass stabs with crisp snare hits from 4 to 18 seconds, relentless high energy, instrumental only.",
  "music_length_ms": 18000,
  "model_id": "music_v2",
  "force_instrumental": true
}' -w 90 -o work/music.json
```

---

## Recommended Cost-Effective Monid Video Commands

### Option 1: Best Budget (~$0.21 per 5s 9:16 clip) — Kling 2.5 Turbo
```bash
monid run -p kling -e /v1/video/kling-2.5-turbo-t2v -i '{
  "prompt": "<PROMPT>",
  "resolution": "720p",
  "aspect_ratio": "9:16",
  "duration": 5
}'
```

### Option 2: Highest Realism / Image-to-Video (~$0.50 per 5s 720p) — Alibaba Wan 3.0
```bash
monid run -p alibaba -e /v1/video/wan3.0 -i '{
  "prompt": "<PROMPT>",
  "resolution": "720P",
  "ratio": "9:16",
  "duration": 5,
  "audio": false
}'
```
