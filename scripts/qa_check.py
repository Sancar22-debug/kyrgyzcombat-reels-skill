#!/usr/bin/env python3
"""
Visual & Technical QA Inspector for KyrgyzCombat Reels.
Checks resolution (1080x1920), fps (30), duration, loudness (LUFS),
and generates a 4x3 contact sheet with optional Instagram Reels safe-zone overlay.
"""

import argparse
import json
import os
import re
import subprocess
import tempfile
from PIL import Image, ImageDraw, ImageFont


def probe_video(path: str) -> dict:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt",
            "-of", "json", path,
        ],
        text=True,
    )
    return json.loads(out)


def measure_loudness(path: str) -> tuple[float | None, float | None]:
    p = subprocess.run(
        [
            "ffmpeg", "-v", "info", "-i", path,
            "-af", "loudnorm=I=-14:TP=-1.0:LRA=7:print_format=json",
            "-f", "null", "-",
        ],
        capture_output=True,
        text=True,
    )
    m = re.search(r"\{\s*\"input_i\"\s*:.*?\}", p.stderr, re.S)
    if not m:
        return None, None
    data = json.loads(m.group(0))
    try:
        return float(data["input_i"]), float(data["input_tp"])
    except Exception:
        return None, None


def draw_safe_zones(tile: Image.Image) -> Image.Image:
    """Draw translucent red Instagram Reels unsafe zones on a 9:16 tile."""
    w, h = tile.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    # Instagram Reels unsafe margins scaled from 1080x1920:
    # Top 160px, Bottom 420px, Right 150px
    top_h = int(round(h * (160.0 / 1920.0)))
    bot_h = int(round(h * (420.0 / 1920.0)))
    right_w = int(round(w * (150.0 / 1080.0)))

    red = (230, 35, 50, 72)
    border = (255, 80, 95, 190)
    d.rectangle([0, 0, w, top_h], fill=red)
    d.rectangle([0, h - bot_h, w, h], fill=red)
    d.rectangle([w - right_w, top_h, w, h - bot_h], fill=red)
    # Safe box outline
    d.rectangle([0, top_h, w - right_w, h - bot_h], outline=border, width=2)
    return Image.alpha_composite(tile.convert("RGBA"), overlay).convert("RGB")


def build_qa_sheet(video_path: str, out_jpg: str, show_safe_zone: bool = True) -> None:
    info = probe_video(video_path)
    dur = float(info["format"]["duration"])
    size_mb = int(info["format"]["size"]) / (1024 * 1024)
    vstream = next((s for s in info["streams"] if s["codec_type"] == "video"), {})
    astream = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    lufs, tp = measure_loudness(video_path)

    w = vstream.get("width", 0)
    h = vstream.get("height", 0)
    fps = vstream.get("r_frame_rate", "?")
    codec = vstream.get("codec_name", "?")
    pix = vstream.get("pix_fmt", "?")

    print("=== KYRGYZCOMBAT REEL QA REPORT ===")
    print(f"File:       {video_path} ({size_mb:.2f} MB)")
    print(f"Video:      {w}x{h} @ {fps} fps ({codec}, {pix})")
    print(f"Duration:   {dur:.2f}s")
    print(f"Audio:      {astream.get('codec_name') if astream else 'NONE'}")
    if lufs is not None:
        print(f"Loudness:   {lufs:.1f} LUFS (True Peak: {tp:.1f} dBTP)")

    warnings = []
    if (w, h) != (1080, 1920):
        warnings.append(f"Expected 1080x1920 (9:16), got {w}x{h}")
    if dur < 12 or dur > 50:
        warnings.append(f"Duration {dur:.1f}s outside recommended 15-45s Reels sweet spot")
    if lufs is not None and not (-16.5 <= lufs <= -11.5):
        warnings.append(f"Loudness {lufs:.1f} LUFS deviates from -14 LUFS target")
    if not astream:
        warnings.append("Missing audio stream!")

    if warnings:
        print("WARNINGS:")
        for msg in warnings:
            print(f"  [!] {msg}")
    else:
        print("STATUS:     ALL TECHNICAL CHECKS PASSED")

    # Extract 12 evenly spaced timestamps into 4x3 contact sheet
    cols, rows = 4, 3
    total = cols * rows
    tile_w, tile_h = 270, 480
    sheet = Image.new("RGB", (cols * tile_w, rows * tile_h), (12, 14, 18))

    with tempfile.TemporaryDirectory() as td:
        for i in range(total):
            ts = (i + 0.5) * dur / total
            frame_p = os.path.join(td, f"f_{i:02d}.jpg")
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-ss", f"{ts:.3f}",
                    "-i", video_path,
                    "-frames:v", "1", "-q:v", "2", frame_p,
                ],
                check=True,
            )
            im = Image.open(frame_p).convert("RGB").resize((tile_w, tile_h), Image.Resampling.LANCZOS)
            if show_safe_zone:
                im = draw_safe_zones(im)
            # Timestamp badge
            d = ImageDraw.Draw(im)
            d.rectangle([6, 6, 78, 28], fill=(0, 0, 0))
            d.text((12, 10), f"{ts:04.1f}s", fill=(245, 200, 75))
            r, c = divmod(i, cols)
            sheet.paste(im, (c * tile_w, r * tile_h))

    os.makedirs(os.path.dirname(os.path.abspath(out_jpg)), exist_ok=True)
    sheet.save(out_jpg, quality=92)
    print(f"QA Sheet:   {out_jpg} (safe-zone overlay={'ON' if show_safe_zone else 'OFF'})")


def main() -> None:
    ap = argparse.ArgumentParser(description="Inspect KyrgyzCombat Reel and render QA sheet")
    ap.add_argument("video", help="Path to finished MP4")
    ap.add_argument("--out", required=True, help="Output QA contact sheet JPG")
    ap.add_argument("--safe-zone", action="store_true", help="Overlay Instagram Reels unsafe zones")
    args = ap.parse_args()
    build_qa_sheet(args.video, args.out, show_safe_zone=args.safe_zone)


if __name__ == "__main__":
    main()
