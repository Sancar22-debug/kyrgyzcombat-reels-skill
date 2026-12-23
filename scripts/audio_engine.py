#!/usr/bin/env python3
"""
Tactical Audio & Procedural SFX Engine for KyrgyzCombat Reels.
Synthesizes cinema-grade military SFX (hits, bass drops, risers, whooshes,
HUD clicks, dark drones), mixes background music + optional voiceover with
auto-ducking, and normalizes to broadcast -14 LUFS / -1 dBFS true peak.
"""

import argparse
import json
import os
import subprocess
import tempfile
import wave
import numpy as np

SR = 48000


def _soft_clip(x: np.ndarray, drive: float = 1.5) -> np.ndarray:
    return np.tanh(x * drive) / np.tanh(drive)


def _moving_avg(x: np.ndarray, win: int) -> np.ndarray:
    if win <= 1:
        return x
    k = np.ones(win, dtype=np.float32) / win
    return np.convolve(x, k, mode="same")


def synth_hit(rng: np.random.Generator) -> np.ndarray:
    """Heavy cinematic war-drum + metallic impact (0.9s stereo)."""
    dur = 0.9
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False, dtype=np.float32)
    # Pitch-dropping drum body 130Hz -> 38Hz
    freq = 38.0 + 92.0 * np.exp(-t * 16.0)
    phase = 2.0 * np.pi * np.cumsum(freq) / SR
    body = np.sin(phase) * np.exp(-t * 4.5) * 0.9
    # Sub weight
    sub = np.sin(2.0 * np.pi * 44.0 * t) * np.exp(-t * 3.2) * 0.65
    # Crisp transient crack + metallic shimmer
    noise = rng.standard_normal(n).astype(np.float32)
    crack = _moving_avg(noise, 4) * np.exp(-t * 35.0) * 0.85
    metal = (np.sin(2.0 * np.pi * 620.0 * t) + 0.5 * np.sin(2.0 * np.pi * 940.0 * t)) * np.exp(-t * 18.0) * 0.16
    mono = _soft_clip(body + sub + crack + metal, 1.6)
    # Slight stereo width on noise tail
    tail_l = _moving_avg(rng.standard_normal(n).astype(np.float32), 18) * np.exp(-t * 6.0) * 0.14
    tail_r = _moving_avg(rng.standard_normal(n).astype(np.float32), 18) * np.exp(-t * 6.0) * 0.14
    return np.stack([mono + tail_l, mono + tail_r], axis=1)


def synth_bass_drop(rng: np.random.Generator) -> np.ndarray:
    """Deep cinema sub-bass drop 72Hz -> 27Hz with punch transient (1.5s stereo)."""
    dur = 1.5
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False, dtype=np.float32)
    freq = 27.0 + 45.0 * np.exp(-t * 3.0)
    phase = 2.0 * np.pi * np.cumsum(freq) / SR
    sub = np.sin(phase) * np.exp(-t * 1.9)
    harm = np.sin(2.0 * phase) * np.exp(-t * 3.8) * 0.35
    punch = np.sin(2.0 * np.pi * (55.0 + 160.0 * np.exp(-t * 45.0)) * t) * np.exp(-t * 22.0) * 0.75
    air = _moving_avg(rng.standard_normal(n).astype(np.float32), 6) * np.exp(-t * 28.0) * 0.5
    mono = _soft_clip(sub * 0.95 + harm + punch + air, 1.9)
    # Fade out cleanly
    fade = np.clip((dur - t) / 0.15, 0.0, 1.0)
    mono *= fade
    return np.stack([mono, mono], axis=1)


def synth_riser(rng: np.random.Generator) -> np.ndarray:
    """1.6s cinematic tension riser building sharply to a cutoff."""
    dur = 1.6
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False, dtype=np.float32)
    u = t / dur
    env = (u ** 2.4) * np.clip((dur - t) / 0.03, 0.0, 1.0)
    # Sweeping saw/sine harmonic cluster
    f1 = 110.0 * (2.0 ** (u * 2.1))
    f2 = 165.0 * (2.0 ** (u * 2.1))
    p1 = 2.0 * np.pi * np.cumsum(f1) / SR
    p2 = 2.0 * np.pi * np.cumsum(f2) / SR
    tone = (np.sin(p1) * 0.45 + np.sin(p2) * 0.3 + np.sin(2.0 * p1) * 0.15) * env
    # Swept filtered air
    nl = rng.standard_normal(n).astype(np.float32)
    nr = rng.standard_normal(n).astype(np.float32)
    # High-pass feel via difference with smoothed version
    air_l = (nl - _moving_avg(nl, 24)) * env * 0.35
    air_r = (nr - _moving_avg(nr, 24)) * env * 0.35
    return np.stack([tone + air_l, tone + air_r], axis=1) * 0.7


def synth_whoosh(rng: np.random.Generator) -> np.ndarray:
    """Crisp stereo whip-whoosh for transitions (0.55s)."""
    dur = 0.55
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False, dtype=np.float32)
    u = t / dur
    env = np.sin(np.pi * u) ** 1.8
    nl = rng.standard_normal(n).astype(np.float32)
    nr = rng.standard_normal(n).astype(np.float32)
    low_l = _moving_avg(nl, 14)
    low_r = _moving_avg(nr, 14)
    bp_l = low_l - _moving_avg(nl, 70)
    bp_r = low_r - _moving_avg(nr, 70)
    # Subtle pitch swoosh
    freq = 180.0 + 420.0 * np.sin(np.pi * u)
    phase = 2.0 * np.pi * np.cumsum(freq) / SR
    swoosh = np.sin(phase) * env * 0.18
    pan_l = np.clip(1.2 - u * 0.8, 0.35, 1.0)
    pan_r = np.clip(0.4 + u * 0.8, 0.35, 1.0)
    return np.stack([(bp_l * 1.4 + swoosh) * env * pan_l, (bp_r * 1.4 + swoosh) * env * pan_r], axis=1) * 0.75


def synth_ui_click(rng: np.random.Generator) -> np.ndarray:
    """Short tactical HUD double-tick (0.16s)."""
    dur = 0.16
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False, dtype=np.float32)
    c1 = np.sin(2.0 * np.pi * 1750.0 * t) * np.exp(-t * 95.0)
    t2 = np.maximum(t - 0.055, 0.0)
    mask2 = (t >= 0.055).astype(np.float32)
    c2 = np.sin(2.0 * np.pi * 2450.0 * t2) * np.exp(-t2 * 110.0) * mask2 * 0.8
    mono = (c1 + c2) * 0.35
    return np.stack([mono, mono], axis=1)


def synth_drone_amb(rng: np.random.Generator) -> np.ndarray:
    """Dark low-frequency tactical outro drone (3.8s stereo)."""
    dur = 3.8
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False, dtype=np.float32)
    env = np.clip(t / 0.45, 0.0, 1.0) * np.clip((dur - t) / 1.1, 0.0, 1.0)
    l = (
        np.sin(2.0 * np.pi * 55.0 * t) * 0.55
        + np.sin(2.0 * np.pi * 82.4 * t) * 0.25
        + np.sin(2.0 * np.pi * 110.3 * t) * 0.15
    ) * env
    r = (
        np.sin(2.0 * np.pi * 55.0 * t) * 0.55
        + np.sin(2.0 * np.pi * 82.7 * t) * 0.25
        + np.sin(2.0 * np.pi * 109.8 * t) * 0.15
    ) * env
    return np.stack([l, r], axis=1) * 0.45


def synth_fallback_music(total_dur: float, rng: np.random.Generator) -> np.ndarray:
    """Fallback dark tactical war-drum & sub-bass pulse when no music file is supplied."""
    n = int(SR * total_dur)
    buf = np.zeros((n, 2), dtype=np.float32)
    t = np.linspace(0, total_dur, n, endpoint=False, dtype=np.float32)
    # Dark D-minor drone bed
    bed = (
        np.sin(2.0 * np.pi * 73.42 * t) * 0.22
        + np.sin(2.0 * np.pi * 110.0 * t) * 0.12
        + np.sin(2.0 * np.pi * 146.83 * t) * 0.08 * (0.5 + 0.5 * np.sin(2.0 * np.pi * 0.25 * t))
    )
    buf[:, 0] += bed
    buf[:, 1] += bed
    # 120 BPM war drum pulse (0.5s beat)
    beat_sec = 0.5
    hit = synth_hit(rng) * 0.55
    idx = 0
    pos_sec = 0.0
    while pos_sec < total_dur - 1.5:
        gain = 1.0 if (idx % 4 == 0) else (0.65 if (idx % 2 == 0) else 0.35)
        start = int(pos_sec * SR)
        end = min(start + len(hit), n)
        buf[start:end] += hit[: end - start] * gain
        pos_sec += beat_sec
        idx += 1
    fade_in = np.clip(t / 0.4, 0.0, 1.0)
    fade_out = np.clip((total_dur - t) / 1.4, 0.0, 1.0)
    buf *= (fade_in * fade_out)[:, None]
    return buf


def decode_audio_ffmpeg(path: str, duration: float) -> np.ndarray:
    """Decode any audio/video file to 48kHz stereo float32 PCM, looped/trimmed to duration."""
    cmd = [
        "ffmpeg", "-v", "error",
        "-stream_loop", "-1",
        "-i", path,
        "-t", f"{duration:.3f}",
        "-vn", "-ac", "2", "-ar", str(SR),
        "-f", "f32le", "pipe:1",
    ]
    raw = subprocess.check_output(cmd)
    arr = np.frombuffer(raw, dtype=np.float32)
    n = int(SR * duration)
    arr = arr.reshape(-1, 2)
    if len(arr) < n:
        pad = np.zeros((n - len(arr), 2), dtype=np.float32)
        arr = np.vstack([arr, pad])
    return arr[:n].copy()


def decode_voiceover_ffmpeg(path: str, duration: float) -> np.ndarray:
    """Decode voiceover without looping, padded to total duration."""
    cmd = [
        "ffmpeg", "-v", "error",
        "-i", path,
        "-t", f"{duration:.3f}",
        "-vn", "-ac", "2", "-ar", str(SR),
        "-f", "f32le", "pipe:1",
    ]
    raw = subprocess.check_output(cmd)
    arr = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)
    n = int(SR * duration)
    out = np.zeros((n, 2), dtype=np.float32)
    m = min(len(arr), n)
    out[:m] = arr[:m]
    return out


def write_wav_16bit(path: str, data: np.ndarray) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    clipped = np.clip(data, -1.0, 1.0)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


SFX_BANK = {
    "hit": synth_hit,
    "bass_drop": synth_bass_drop,
    "riser": synth_riser,
    "whoosh": synth_whoosh,
    "ui_click": synth_ui_click,
    "drone_amb": synth_drone_amb,
}


def resolve_path(base_dir: str, p: str | None) -> str | None:
    if not p:
        return None
    if os.path.isabs(p):
        return p
    return os.path.normpath(os.path.join(base_dir, p))


def build_master_audio(project_path: str, out_wav: str) -> None:
    base_dir = os.path.dirname(os.path.abspath(project_path))
    with open(project_path, "r", encoding="utf-8") as f:
        proj = json.load(f)

    shots = proj["shots"]
    total_dur = float(sum(float(s["duration"]) for s in shots))
    n = int(round(total_dur * SR))
    rng = np.random.default_rng(42)

    # 1. Music track
    music_path = resolve_path(base_dir, proj.get("music"))
    music_vol = float(proj.get("music_volume", 0.85))
    if music_path and os.path.exists(music_path):
        music = decode_audio_ffmpeg(music_path, total_dur)
        t = np.linspace(0, total_dur, len(music), endpoint=False, dtype=np.float32)
        fade_in = np.clip(t / 0.25, 0.0, 1.0)
        fade_out = np.clip((total_dur - t) / 1.25, 0.0, 1.0)
        music *= (fade_in * fade_out)[:, None]
        # Normalize music RMS gently before mixing
        rms = float(np.sqrt(np.mean(music ** 2)) + 1e-6)
        music = music * (0.20 / rms) * music_vol
    else:
        music = synth_fallback_music(total_dur, rng) * music_vol

    if len(music) < n:
        music = np.vstack([music, np.zeros((n - len(music), 2), dtype=np.float32)])
    music = music[:n]

    # 2. Optional voiceover with automatic music ducking
    vo_path = resolve_path(base_dir, proj.get("voiceover"))
    vo = np.zeros((n, 2), dtype=np.float32)
    if vo_path and os.path.exists(vo_path):
        vo = decode_voiceover_ffmpeg(vo_path, total_dur)
        vo_rms = float(np.sqrt(np.mean(vo ** 2)) + 1e-6)
        vo = vo * (0.24 / vo_rms)
        # Smooth ducking envelope (duck music to 42% during speech)
        env = np.abs(vo).mean(axis=1)
        smooth_env = _moving_avg(env, int(SR * 0.25))
        speech_mask = np.clip(smooth_env / (0.04 + 1e-6), 0.0, 1.0)
        duck_gain = 1.0 - 0.58 * speech_mask
        music *= duck_gain[:, None]

    # 3. Synthesize & place SFX cues
    sfx_bus = np.zeros((n, 2), dtype=np.float32)
    sfx_vol = float(proj.get("sfx_volume", 0.72))
    cached_sfx: dict[str, np.ndarray] = {}
    cursor = 0.0
    for shot in shots:
        for cue in shot.get("sfx", []):
            stype = cue.get("type", "hit")
            if stype not in SFX_BANK:
                continue
            if stype not in cached_sfx:
                cached_sfx[stype] = SFX_BANK[stype](rng)
            clip = cached_sfx[stype]
            at_sec = cursor + float(cue.get("at", 0.0))
            gain = float(cue.get("gain", 0.8)) * sfx_vol * 0.42
            start_idx = int(round(at_sec * SR))
            if start_idx < 0:
                clip = clip[-start_idx:]
                start_idx = 0
            if start_idx >= n:
                continue
            end_idx = min(start_idx + len(clip), n)
            sfx_bus[start_idx:end_idx] += clip[: end_idx - start_idx] * gain
        cursor += float(shot["duration"])

    # 4. Mix and apply broadcast -14 LUFS loudness normalization via FFmpeg
    mix = _soft_clip(music + sfx_bus + vo, 1.15)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp_wav = tmp.name
    try:
        write_wav_16bit(tmp_wav, mix)
        os.makedirs(os.path.dirname(os.path.abspath(out_wav)), exist_ok=True)
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", tmp_wav,
                "-af", "loudnorm=I=-14:TP=-1.0:LRA=7",
                "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le",
                out_wav,
            ],
            check=True,
        )
    finally:
        if os.path.exists(tmp_wav):
            os.remove(tmp_wav)

    print(f"[audio_engine] Master audio written -> {out_wav} ({total_dur:.2f}s, -14 LUFS target)")


def main() -> None:
    ap = argparse.ArgumentParser(description="Build tactical SFX + master audio for KyrgyzCombat Reels")
    ap.add_argument("project", help="Path to project.json")
    ap.add_argument("--out", required=True, help="Output master WAV path")
    args = ap.parse_args()
    build_master_audio(args.project, args.out)


if __name__ == "__main__":
    main()
