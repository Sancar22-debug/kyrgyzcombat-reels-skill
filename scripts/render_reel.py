#!/usr/bin/env python3
"""
KyrgyzCombat Reels 1080x1920 30fps Tactical Video Compositor.
Turns a project.json storyboard (real clips, photos, AI videos, emblems, audio)
into a broadcast-grade vertical Instagram Reel with:
- Strict 1080x1920 9:16 full-bleed framing (auto-crops horizontal clips cleanly)
- Unified military cinematic color grading (4 presets) + vignette + film grain
- Instagram Reels safe-zone-enforced HUD, chapter pills, circular unit emblem,
  animated progress bar, and live frosted-glass Kyrgyz Cyrillic info cards
- Kinetic instant-action hooks, climax beat-drop quotes, smooth transitions
- Mathematically crisp vector-style Kyrgyz Republic flag + emblem outro
"""

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import textwrap
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


# ---------------------------------------------------------------------------
# Easing & Math Helpers
# ---------------------------------------------------------------------------
def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def ease_out_cubic(t: float) -> float:
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_out_cubic(t: float) -> float:
    t = clamp(t)
    return 4 * t * t * t if t < 0.5 else 1.0 - ((-2 * t + 2) ** 3) / 2.0


def ease_out_back(t: float) -> float:
    t = clamp(t)
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((t - 1.0) ** 3) + c1 * ((t - 1.0) ** 2)


def resolve_path(base_dir: str, p: str | None) -> str | None:
    if not p:
        return None
    if os.path.isabs(p):
        return p
    return os.path.normpath(os.path.join(base_dir, p))


# ---------------------------------------------------------------------------
# Kyrgyz Cyrillic Font Discovery (Guaranteed Ө, Ү, Ң Support)
# ---------------------------------------------------------------------------
BOLD_CANDIDATES = [
    "/usr/share/fonts/TTF/DejaVuSansCondensed-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "C:/Windows/Fonts/segoeuib.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]

REG_CANDIDATES = [
    "/usr/share/fonts/TTF/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/liberation/LiberationSans-Regular.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "C:/Windows/Fonts/segoeui.ttf",
    "C:/Windows/Fonts/arial.ttf",
]

MONO_CANDIDATES = [
    "/usr/share/fonts/TTF/DejaVuSansMono-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "/usr/share/fonts/liberation/LiberationMono-Bold.ttf",
    "/System/Library/Fonts/Menlo.ttc",
    "C:/Windows/Fonts/consolab.ttf",
]


def _fc_match(pattern: str) -> str | None:
    if not shutil.which("fc-match"):
        return None
    try:
        out = subprocess.check_output(["fc-match", "-f", "%{file}", pattern], text=True).strip()
        if out and os.path.exists(out):
            return out
    except Exception:
        pass
    return None


def find_font(candidates: list[str], fc_query: str) -> str | None:
    for c in candidates:
        if os.path.exists(c):
            return c
    return _fc_match(fc_query)


class FontKit:
    def __init__(self) -> None:
        self.bold_path = find_font(BOLD_CANDIDATES, ":lang=ky:weight=bold")
        self.reg_path = find_font(REG_CANDIDATES, ":lang=ky:weight=regular") or self.bold_path
        self.mono_path = find_font(MONO_CANDIDATES, ":lang=ky:spacing=mono:weight=bold") or self.bold_path
        self._cache: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}

    def get(self, style: str, size: int) -> ImageFont.FreeTypeFont:
        key = (style, size)
        if key not in self._cache:
            path = self.bold_path if style == "bold" else (self.mono_path if style == "mono" else self.reg_path)
            if path:
                self._cache[key] = ImageFont.truetype(path, size=size)
            else:
                self._cache[key] = ImageFont.load_default()
        return self._cache[key]


# ---------------------------------------------------------------------------
# Color Grading Presets & Cinematic Finish
# ---------------------------------------------------------------------------
GRADE_PRESETS = {
    "tactical-dark": {
        "contrast": 1.16,
        "brightness": -0.025,
        "saturation": 0.92,
        "shadow_tint": np.array([-0.018, 0.004, 0.024], dtype=np.float32),   # cool steel-teal shadows
        "high_tint": np.array([0.028, 0.012, -0.016], dtype=np.float32),     # warm amber-gold highlights
    },
    "mountain-steel": {
        "contrast": 1.15,
        "brightness": -0.01,
        "saturation": 0.85,
        "shadow_tint": np.array([-0.024, 0.002, 0.032], dtype=np.float32),
        "high_tint": np.array([0.010, 0.012, 0.018], dtype=np.float32),
    },
    "desert-gold": {
        "contrast": 1.14,
        "brightness": -0.015,
        "saturation": 1.02,
        "shadow_tint": np.array([-0.008, 0.004, 0.010], dtype=np.float32),
        "high_tint": np.array([0.040, 0.018, -0.025], dtype=np.float32),
    },
    "night-ops": {
        "contrast": 1.24,
        "brightness": -0.045,
        "saturation": 0.80,
        "shadow_tint": np.array([-0.025, 0.012, 0.030], dtype=np.float32),
        "high_tint": np.array([0.005, 0.020, 0.022], dtype=np.float32),
    },
}


class CinemaGrader:
    def __init__(self, w: int, h: int, preset_name: str, grain: float) -> None:
        self.w = w
        self.h = h
        self.cfg = GRADE_PRESETS.get(preset_name, GRADE_PRESETS["tactical-dark"])
        self.grain = float(grain)
        self.rng = np.random.default_rng(1337)

        # Precompute vignette + top/bottom dark scrim multiplier (H, W, 1)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        nx = (xx / w - 0.5) * 2.0
        ny = (yy / h - 0.5) * 2.0
        rad = np.sqrt(nx * nx * 0.85 + ny * ny * 0.95)
        vig = 1.0 - 0.42 * np.clip((rad - 0.42) / 0.95, 0.0, 1.0) ** 1.6

        # Smooth top scrim (for HUD) and bottom scrim (for cards + Instagram UI)
        top_scrim = 1.0 - 0.48 * np.clip(1.0 - (yy / (h * 0.22)), 0.0, 1.0) ** 1.7
        bot_scrim = 1.0 - 0.62 * np.clip((yy - h * 0.54) / (h * 0.46), 0.0, 1.0) ** 1.5
        self.scrim = (vig * top_scrim * bot_scrim)[..., None].astype(np.float32)

    def process(self, rgb_u8: np.ndarray, extra_dim: float = 0.0) -> np.ndarray:
        img = rgb_u8.astype(np.float32) * (1.0 / 255.0)
        # Contrast + brightness around mid-gray
        c = self.cfg["contrast"]
        b = self.cfg["brightness"]
        img = (img - 0.5) * c + 0.5 + b
        img = np.clip(img, 0.0, 1.0)

        # Luma & saturation control
        luma = img[..., 0:1] * 0.299 + img[..., 1:2] * 0.587 + img[..., 2:3] * 0.114
        sat = self.cfg["saturation"]
        img = luma + (img - luma) * sat

        # Split-toning (shadows vs highlights)
        sh_w = np.clip(1.0 - luma * 1.8, 0.0, 1.0)
        hi_w = np.clip((luma - 0.45) * 1.8, 0.0, 1.0)
        img = img + sh_w * self.cfg["shadow_tint"] + hi_w * self.cfg["high_tint"]

        # Vignette + scrims
        img *= self.scrim
        if extra_dim > 0.0:
            img *= (1.0 - extra_dim)

        # Subtle animated 35mm grain (downsampled 2x for organic film feel + speed)
        if self.grain > 0.001:
            g_small = self.rng.normal(0.0, self.grain, (self.h // 2, self.w // 2, 1)).astype(np.float32)
            g = np.repeat(np.repeat(g_small, 2, axis=0), 2, axis=1)
            img += g

        return np.clip(img * 255.0, 0.0, 255.0).astype(np.uint8)


# ---------------------------------------------------------------------------
# Vector-Crisp Kyrgyz Republic Flag & Circular Emblem Loaders
# ---------------------------------------------------------------------------
def render_kyrgyz_flag(width: int = 340, height: int = 204) -> Image.Image:
    """Render an accurate, razor-sharp Kyrgyz Republic flag with 40 sun rays & tündük."""
    scale = 4
    W, H = width * scale, height * scale
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    crimson = (232, 17, 45, 255)
    gold = (255, 232, 20, 255)

    # Rounded flag rectangle
    rad = int(10 * scale)
    d.rounded_rectangle([0, 0, W - 1, H - 1], radius=rad, fill=crimson)

    cx, cy = W / 2.0, H / 2.0
    r_sun = H * 0.178
    r_ray_outer = H * 0.312
    r_ray_base = r_sun * 0.96

    # 40 crisp golden sun rays
    n_rays = 40
    for i in range(n_rays):
        ang = (2.0 * math.pi * i) / n_rays - math.pi / 2.0
        half_w = (2.0 * math.pi / n_rays) * 0.28
        p_tip = (cx + math.cos(ang) * r_ray_outer, cy + math.sin(ang) * r_ray_outer)
        p_l = (cx + math.cos(ang - half_w) * r_ray_base, cy + math.sin(ang - half_w) * r_ray_base)
        p_r = (cx + math.cos(ang + half_w) * r_ray_base, cy + math.sin(ang + half_w) * r_ray_base)
        d.polygon([p_l, p_tip, p_r], fill=gold)

    # Central golden sun disk
    d.ellipse([cx - r_sun, cy - r_sun, cx + r_sun, cy + r_sun], fill=gold)

    # Inner crimson ring for tündük
    r_inner = r_sun * 0.80
    d.ellipse([cx - r_inner, cy - r_inner, cx + r_inner, cy + r_inner], fill=crimson)

    # Outer tündük gold rim + inner crimson cavity
    r_rim_out = r_sun * 0.72
    r_rim_in = r_sun * 0.59
    d.ellipse([cx - r_rim_out, cy - r_rim_out, cx + r_rim_out, cy + r_rim_out], fill=gold)
    d.ellipse([cx - r_rim_in, cy - r_rim_in, cx + r_rim_in, cy + r_rim_in], fill=crimson)

    # Authentic tündük curved 3x3 lattice ribs (clipped to r_rim_in)
    lattice = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lattice)
    rib_w = max(2, int(r_sun * 0.085))
    offsets = [-0.24, 0.0, 0.24]
    # Draw smooth arched ribbons crossing from top-left<->bottom-right and top-right<->bottom-left
    for sign in (-1, 1):
        for off in offsets:
            pts = []
            for k in range(33):
                u = (k / 32.0) * 2.0 - 1.0  # -1..1
                # Slight outward bow along the rib
                lx = u * r_rim_in * 1.15
                ly = (off + 0.14 * (1.0 - u * u) * (1 if off >= 0 else -1)) * r_rim_in * 1.25
                # Rotate by +/- 45 deg
                ang = math.radians(45 * sign)
                rx = lx * math.cos(ang) - ly * math.sin(ang)
                ry = lx * math.sin(ang) + ly * math.cos(ang)
                pts.append((cx + rx, cy + ry))
            ld.line(pts, fill=gold, width=rib_w, joint="curve")

    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([cx - r_rim_in, cy - r_rim_in, cx + r_rim_in, cy + r_rim_in], fill=255)
    im.paste(lattice, (0, 0), mask)

    # Subtle metallic border + sheen
    d.rounded_rectangle([2, 2, W - 3, H - 3], radius=rad, outline=(255, 220, 120, 140), width=max(2, scale))
    return im.resize((width, height), Image.Resampling.LANCZOS)


def load_circular_emblem(path: str | None, diameter: int = 116) -> Image.Image | None:
    """Load an emblem image, mask into a crisp circle with brushed-gold double ring & drop shadow."""
    if not path or not os.path.exists(path):
        return None
    pad = 16
    out_sz = diameter + pad * 2
    canvas = Image.new("RGBA", (out_sz, out_sz), (0, 0, 0, 0))

    # Drop shadow
    sh = Image.new("RGBA", (out_sz, out_sz), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.ellipse([pad - 2, pad + 3, pad + diameter + 2, pad + diameter + 7], fill=(0, 0, 0, 170))
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    canvas = Image.alpha_composite(canvas, sh)

    # Center-crop emblem tightly (trim solid black outer margin slightly if square emblem)
    src = Image.open(path).convert("RGBA")
    sw, sh_im = src.size
    m = min(sw, sh_im)
    crop_box = ((sw - m) // 2, (sh_im - m) // 2, (sw + m) // 2, (sh_im + m) // 2)
    src = src.crop(crop_box)
    # Trim ~11% border so circular crest fills badge edge-to-edge nicely
    inset = int(m * 0.11)
    if m - 2 * inset > 64:
        src = src.crop((inset, inset, m - inset, m - inset))
    src = src.resize((diameter, diameter), Image.Resampling.LANCZOS)

    mask = Image.new("L", (diameter, diameter), 0)
    ImageDraw.Draw(mask).ellipse([2, 2, diameter - 3, diameter - 3], fill=255)

    badge = Image.new("RGBA", (diameter, diameter), (0, 0, 0, 0))
    badge.paste(src, (0, 0), mask)

    bd = ImageDraw.Draw(badge)
    bd.ellipse([1, 1, diameter - 2, diameter - 2], outline=(242, 198, 78, 245), width=3)
    bd.ellipse([5, 5, diameter - 6, diameter - 6], outline=(255, 245, 200, 110), width=1)

    canvas.paste(badge, (pad, pad), badge)
    return canvas


# ---------------------------------------------------------------------------
# Source Media Frame Generators (Clips & Ken Burns Stills)
# ---------------------------------------------------------------------------
def crop_zoom_frame(rgb: np.ndarray, target_w: int, target_h: int, zoom: float, pan_x: float, pan_y: float, shake_x: int = 0, shake_y: int = 0) -> np.ndarray:
    """Smooth high-quality crop/zoom/pan from an oversized RGB buffer to target_w x target_h."""
    sh, sw, _ = rgb.shape
    zoom = max(1.0, zoom)
    crop_w = int(round(sw / zoom))
    crop_h = int(round(sh / zoom))
    cx = sw * 0.5 + pan_x * sw + shake_x
    cy = sh * 0.5 + pan_y * sh + shake_y
    x0 = int(round(clamp(cx - crop_w * 0.5, 0, sw - crop_w)))
    y0 = int(round(clamp(cy - crop_h * 0.5, 0, sh - crop_h)))
    sub = rgb[y0 : y0 + crop_h, x0 : x0 + crop_w]
    if sub.shape[1] == target_w and sub.shape[0] == target_h:
        return sub
    return np.asarray(Image.fromarray(sub).resize((target_w, target_h), Image.Resampling.BILINEAR))


def load_clip_frames(path: str, start_sec: float, duration_sec: float, fps: int, out_w: int, out_h: int, speed: float = 1.0) -> list[np.ndarray]:
    """Decode trimmed clip into exact-length list of full-bleed 9:16 RGB frames (oversized 1.15x for smooth zoom/shake)."""
    n_frames = max(1, int(round(duration_sec * fps)))
    ov_w = int(round(out_w * 1.16)) // 2 * 2
    ov_h = int(round(out_h * 1.16)) // 2 * 2
    src_dur = duration_sec * max(speed, 0.25) + 0.5

    vf = (
        f"setpts=PTS/{speed:.4f},"
        f"fps={fps},"
        f"scale={ov_w}:{ov_h}:force_original_aspect_ratio=increase,"
        f"crop={ov_w}:{ov_h}"
    )
    cmd = [
        "ffmpeg", "-v", "error",
        "-stream_loop", "-1",
        "-ss", f"{start_sec:.3f}",
        "-i", path,
        "-t", f"{duration_sec + 0.25:.3f}",
        "-vf", vf,
        "-frames:v", str(n_frames),
        "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1",
    ]
    raw = subprocess.check_output(cmd)
    frame_bytes = ov_w * ov_h * 3
    got = len(raw) // frame_bytes
    frames = []
    for i in range(got):
        arr = np.frombuffer(raw, dtype=np.uint8, count=frame_bytes, offset=i * frame_bytes).reshape((ov_h, ov_w, 3))
        frames.append(arr.copy())
    if not frames:
        raise RuntimeError(f"Could not decode frames from clip: {path}")
    while len(frames) < n_frames:
        frames.append(frames[-1])
    return frames[:n_frames]


def load_still_base(path: str, out_w: int, out_h: int) -> np.ndarray:
    """Load an image and cover-scale it to 1.22x canvas for crisp Ken Burns motion."""
    ov_w = int(round(out_w * 1.22))
    ov_h = int(round(out_h * 1.22))
    im = Image.open(path).convert("RGB")
    iw, ih = im.size
    scale = max(ov_w / iw, ov_h / ih)
    nw, nh = int(round(iw * scale)), int(round(ih * scale))
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    x0 = (nw - ov_w) // 2
    y0 = (nh - ov_h) // 2
    im = im.crop((x0, y0, x0 + ov_w, y0 + ov_h))
    return np.asarray(im)


def render_outro_bg(w: int, h: int, t_norm: float) -> np.ndarray:
    """Animated crimson-to-obsidian radial tactical backdrop with floating golden dust embers."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx / w - 0.48) * 1.7
    ny = (yy / h - 0.34) * 1.5
    dist = np.sqrt(nx * nx + ny * ny)
    glow = np.exp(-dist * 2.15) * (0.88 + 0.12 * math.sin(t_norm * math.pi * 2.0))

    r = 10.0 + glow * 112.0
    g = 11.0 + glow * 14.0
    b = 17.0 + glow * 22.0
    bg = np.stack([r, g, b], axis=2)

    # Subtle diagonal tactical grid lines
    grid_mask = (((xx.astype(np.int32) + yy.astype(np.int32)) % 96) == 0).astype(np.float32)
    bg += grid_mask[..., None] * 5.0

    arr = np.clip(bg, 0, 255).astype(np.uint8)
    # Floating golden embers
    im = Image.fromarray(arr).convert("RGBA")
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for i in range(26):
        seed = (i * 97 + 13) % 100
        px = int(((seed * 13.7 + math.sin(t_norm * 3.0 + i) * 28.0) % (w - 80)) + 40)
        py = int((h - ((t_norm * (260 + (i % 5) * 90) + i * 79) % (h + 120))) % h)
        rad = 2 + (i % 3)
        alpha = int(45 + 90 * (0.5 + 0.5 * math.sin(t_norm * 6.0 + i * 1.7)))
        d.ellipse([px - rad, py - rad, px + rad, py + rad], fill=(248, 206, 92, alpha))
    return np.asarray(Image.alpha_composite(im, ov).convert("RGB"))


# ---------------------------------------------------------------------------
# HUD, Glassmorphism Cards, Hooks, Quotes & Outro Compositing
# ---------------------------------------------------------------------------
def draw_text_shadow(draw: ImageDraw.ImageDraw, pos: tuple[int, int], text: str, font: ImageFont.FreeTypeFont, fill: tuple, shadow: tuple = (0, 0, 0, 210), offset: int = 3) -> None:
    x, y = pos
    draw.text((x + offset, y + offset), text, font=font, fill=shadow)
    draw.text((x, y), text, font=font, fill=fill)


def draw_hud_chrome(
    base_rgba: Image.Image,
    fonts: FontKit,
    global_progress: float,
    chapter: str | None,
    telemetry: str | None,
    emblem: Image.Image | None,
    show_progress: bool,
    show_reticle: bool,
    shot_t: float,
) -> Image.Image:
    w, h = base_rgba.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # Safe bounds: top >= 166, right <= 924, bottom <= 1490
    left = 56
    safe_right = 918

    # 1. Animated top progress bar (y=170)
    if show_progress:
        bar_y = 170
        bar_w = safe_right - left
        d.rounded_rectangle([left, bar_y, safe_right, bar_y + 5], radius=3, fill=(255, 255, 255, 48))
        fill_w = max(8, int(bar_w * clamp(global_progress)))
        d.rounded_rectangle([left, bar_y, left + fill_w, bar_y + 5], radius=3, fill=(242, 198, 78, 240))
        d.ellipse([left + fill_w - 5, bar_y - 2, left + fill_w + 5, bar_y + 7], fill=(255, 238, 160, 255))

    # 2. Subtle tactical corner reticle brackets inside safe zone
    if show_reticle:
        rc = (242, 198, 78, 65)
        L = 22
        # Top-left & top-right & bottom-left & bottom-right safe corners
        d.line([(left, 200), (left, 200 - L), (left + L, 200 - L)], fill=rc, width=2)
        d.line([(safe_right, 200), (safe_right, 200 - L), (safe_right - L, 200 - L)], fill=rc, width=2)
        d.line([(left, 1465), (left, 1465 + L), (left + L, 1465 + L)], fill=rc, width=2)
        d.line([(safe_right, 1465), (safe_right, 1465 + L), (safe_right - L, 1465 + L)], fill=rc, width=2)

    # 3. Chapter pill (top-left, y=198)
    if chapter:
        enter = ease_out_cubic(shot_t / 0.30)
        slide_x = int((1.0 - enter) * -36)
        alpha_m = enter
        f_ch = fonts.get("bold", 26)
        bbox = d.textbbox((0, 0), chapter, font=f_ch)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        px0 = left + slide_x
        py0 = 198
        pw = tw + 56
        ph = 48
        d.rounded_rectangle(
            [px0, py0, px0 + pw, py0 + ph],
            radius=24,
            fill=(10, 14, 22, int(195 * alpha_m)),
            outline=(242, 198, 78, int(175 * alpha_m)),
            width=2,
        )
        # Pulsing crimson status dot
        pulse = 0.65 + 0.35 * math.sin(shot_t * 7.0)
        d.ellipse(
            [px0 + 18, py0 + 17, px0 + 32, py0 + 31],
            fill=(232, 30, 52, int(255 * pulse * alpha_m)),
        )
        d.text((px0 + 42, py0 + (ph - th) // 2 - 3), chapter, font=f_ch, fill=(248, 248, 250, int(255 * alpha_m)))

    # 4. Subtle tactical telemetry line under chapter pill (with soft shadow for bright skies)
    if telemetry:
        f_tel = fonts.get("mono", 18)
        draw_text_shadow(d, (left + 4, 256), telemetry, f_tel, (232, 238, 245, 190), (0, 0, 0, 195), 2)

    out = Image.alpha_composite(base_rgba, ov)

    # 5. Circular unit emblem top-right inside safe zone (x=780..924, y=184..328)
    if emblem is not None:
        ew, eh = emblem.size
        ex = safe_right - ew + 10
        ey = 186
        out.paste(emblem, (ex, ey), emblem)

    return out


def draw_hook_overlay(base_rgba: Image.Image, fonts: FontKit, hook: dict, shot_t: float, shot_dur: float) -> Image.Image:
    enter_sec = float(hook.get("enter_sec", 0.12))
    if shot_t < enter_sec:
        return base_rgba
    u = ease_out_cubic((shot_t - enter_sec) / 0.32)
    fade_out = clamp((shot_dur - shot_t) / 0.22)
    alpha = u * fade_out
    if alpha <= 0.01:
        return base_rgba

    w, h = base_rgba.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    left = 56
    slide_y = int((1.0 - u) * 44)
    base_y = 1045 + slide_y

    # Kicker pill
    kicker = hook.get("kicker", "")
    if kicker:
        f_k = fonts.get("bold", 25)
        kb = d.textbbox((0, 0), kicker, font=f_k)
        kw = kb[2] - kb[0]
        d.rounded_rectangle(
            [left, base_y, left + kw + 34, base_y + 44],
            radius=8,
            fill=(212, 24, 46, int(235 * alpha)),
        )
        d.text((left + 17, base_y + 7), kicker, font=f_k, fill=(255, 255, 255, int(255 * alpha)))
        base_y += 60

    # Big bold uppercase Kyrgyz headline (max width ~855px)
    headline = hook.get("headline", "")
    accent_word = hook.get("accent_word", "")
    f_h = fonts.get("bold", 68)
    lines = headline.split("\n")
    cur_y = base_y
    for line in lines:
        if accent_word and accent_word in line:
            parts = line.split(accent_word)
            cur_x = left
            for idx, part in enumerate(parts):
                if part:
                    draw_text_shadow(d, (cur_x, cur_y), part, f_h, (255, 255, 255, int(255 * alpha)), (0, 0, 0, int(225 * alpha)), 4)
                    cur_x += d.textbbox((0, 0), part, font=f_h)[2]
                if idx < len(parts) - 1:
                    draw_text_shadow(d, (cur_x, cur_y), accent_word, f_h, (248, 206, 78, int(255 * alpha)), (0, 0, 0, int(235 * alpha)), 4)
                    cur_x += d.textbbox((0, 0), accent_word, font=f_h)[2]
        else:
            draw_text_shadow(d, (left, cur_y), line, f_h, (255, 255, 255, int(255 * alpha)), (0, 0, 0, int(225 * alpha)), 4)
        cur_y += 82

    # Animated sweeping gold-to-crimson underline
    bar_u = ease_out_cubic((shot_t - enter_sec - 0.08) / 0.36)
    bar_w = int(340 * bar_u)
    if bar_w > 6:
        d.rounded_rectangle([left, cur_y + 6, left + bar_w, cur_y + 13], radius=4, fill=(248, 206, 78, int(245 * alpha)))

    return Image.alpha_composite(base_rgba, ov)


def draw_glass_card(base_rgba: Image.Image, fonts: FontKit, card: dict, shot_t: float, shot_dur: float) -> Image.Image:
    enter_sec = float(card.get("enter_sec", 0.25))
    if shot_t < enter_sec:
        return base_rgba
    u = ease_out_cubic((shot_t - enter_sec) / 0.36)
    fade_out = clamp((shot_dur - shot_t) / 0.20)
    alpha = u * fade_out
    if alpha <= 0.01:
        return base_rgba

    w, h = base_rgba.size
    left = 56
    right = 910  # strictly < 930 safe right margin!
    card_w = right - left

    title = card.get("title", "")
    bullets = card.get("bullets", [])

    f_title = fonts.get("bold", 40)
    f_body = fonts.get("reg", 30)

    # Wrap bullet text cleanly to fit card width
    wrapped_bullets: list[list[str]] = []
    for b in bullets:
        wrapped_bullets.append(textwrap.wrap(b, width=36))

    line_h = 40
    total_bullet_lines = sum(len(lines) for lines in wrapped_bullets)
    card_h = 34 + 54 + total_bullet_lines * line_h + max(0, len(wrapped_bullets) - 1) * 10 + 28
    # Anchor bottom of card at y=1450 (safely above Instagram 420px bottom zone = y 1500!)
    slide_y = int((1.0 - u) * 42)
    y1 = 1450 + slide_y
    y0 = y1 - card_h

    # Real frosted-glass blur of the live video behind the card!
    crop_box = (left, max(0, y0), right, min(h, y1))
    if crop_box[3] > crop_box[1]:
        bg_crop = base_rgba.crop(crop_box).filter(ImageFilter.GaussianBlur(radius=16))
        # Dark obsidian glass tint
        tint = Image.new("RGBA", bg_crop.size, (10, 14, 22, int(195 * alpha)))
        frosted = Image.alpha_composite(bg_crop, tint)
        mask = Image.new("L", bg_crop.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, bg_crop.size[0] - 1, bg_crop.size[1] - 1], radius=18, fill=int(255 * alpha))
        base_rgba = base_rgba.copy()
        base_rgba.paste(frosted, (crop_box[0], crop_box[1]), mask)

    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # Crisp metallic card border
    d.rounded_rectangle(
        [left, y0, right, y1],
        radius=18,
        outline=(255, 255, 255, int(62 * alpha)),
        width=2,
    )

    # Animated glowing gold-crimson left accent bar
    bar_h = int((card_h - 32) * ease_out_cubic((shot_t - enter_sec) / 0.42))
    if bar_h > 8:
        d.rounded_rectangle([left + 16, y0 + 16, left + 23, y0 + 16 + bar_h], radius=4, fill=(245, 200, 74, int(250 * alpha)))
        # Top crimson tip
        d.rounded_rectangle([left + 16, y0 + 16, left + 23, y0 + 16 + min(bar_h, 28)], radius=4, fill=(232, 28, 52, int(250 * alpha)))

    # Card title (bold brushed gold)
    tx = left + 42
    ty = y0 + 26
    draw_text_shadow(d, (tx, ty), title, f_title, (248, 206, 82, int(255 * alpha)), (0, 0, 0, int(180 * alpha)), 2)

    # Bullets (crisp white with gold diamond marker)
    cy = ty + 58
    for lines in wrapped_bullets:
        # Small gold diamond
        dx, dy = tx + 6, cy + 16
        d.polygon([(dx, dy - 6), (dx + 6, dy), (dx, dy + 6), (dx - 6, dy)], fill=(245, 200, 74, int(240 * alpha)))
        for idx, ln in enumerate(lines):
            draw_text_shadow(d, (tx + 24, cy), ln, f_body, (244, 246, 250, int(250 * alpha)), (0, 0, 0, int(160 * alpha)), 2)
            cy += line_h
        cy += 8

    return Image.alpha_composite(base_rgba, ov)


def draw_quote_overlay(base_rgba: Image.Image, fonts: FontKit, quote: dict, shot_t: float, shot_dur: float) -> Image.Image:
    enter_sec = float(quote.get("enter_sec", 0.08))
    if shot_t < enter_sec:
        return base_rgba
    u = ease_out_cubic((shot_t - enter_sec) / 0.22)
    fade_out = clamp((shot_dur - shot_t) / 0.16)
    alpha = u * fade_out
    if alpha <= 0.01:
        return base_rgba

    w, h = base_rgba.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # Soft vertical gradient dark scrim across middle safe area (no hard band edges)
    scrim_top, scrim_bot = 680, 1180
    mid = (scrim_top + scrim_bot) // 2
    half = (scrim_bot - scrim_top) / 2.0
    for y in range(scrim_top, scrim_bot, 4):
        dist = abs(y - mid) / half
        a = int(145 * alpha * (math.cos(dist * math.pi * 0.5) ** 1.4))
        if a > 0:
            d.rectangle([0, y, w, min(scrim_bot, y + 4)], fill=(6, 9, 14, a))

    line1 = quote.get("line1", "")
    line2 = quote.get("line2", "")
    highlight = quote.get("highlight", "")
    f_q = fonts.get("bold", 62)

    # Center horizontally inside safe region (56..918 -> cx=487)
    cx = 487
    slide = int((1.0 - u) * 28)

    # Thin gold accent line above quote
    bar_w = int(120 * u)
    d.rounded_rectangle([cx - bar_w // 2, 825 + slide, cx + bar_w // 2, 831 + slide], radius=3, fill=(245, 200, 74, int(240 * alpha)))

    for idx, line in enumerate([line1, line2]):
        if not line:
            continue
        bb = d.textbbox((0, 0), line, font=f_q)
        tw = bb[2] - bb[0]
        tx = int(cx - tw / 2)
        ty = 856 + idx * 80 + slide
        color = (248, 206, 78, int(255 * alpha)) if (highlight and highlight in line) else (255, 255, 255, int(255 * alpha))
        draw_text_shadow(d, (tx, ty), line, f_q, color, (0, 0, 0, int(235 * alpha)), 4)

    return Image.alpha_composite(base_rgba, ov)


def draw_outro_overlay(
    base_rgba: Image.Image,
    fonts: FontKit,
    shot: dict,
    flag_img: Image.Image | None,
    emblem_lg: Image.Image | None,
    shot_t: float,
    shot_dur: float,
) -> Image.Image:
    w, h = base_rgba.size
    u = ease_out_cubic(shot_t / 0.55)
    fade_out = clamp((shot_dur - shot_t) / 0.35)
    alpha = u * fade_out
    if alpha <= 0.01:
        return base_rgba

    out = base_rgba.copy()
    # Center inside safe width (56..918 -> cx=487)
    cx = 487
    y_cursor = 290 + int((1.0 - u) * 30)

    # 1. Vector-crisp Kyrgyz Republic Flag
    if shot.get("flag", True) and flag_img is not None:
        fw, fh = flag_img.size
        # Apply alpha fade cleanly
        f_copy = flag_img.copy()
        if alpha < 0.99:
            a = f_copy.split()[3].point(lambda p: int(p * alpha))
            f_copy.putalpha(a)
        out.paste(f_copy, (cx - fw // 2, y_cursor), f_copy)
        y_cursor += fh + 42

    # 2. Unit Emblem Crest
    if emblem_lg is not None:
        ew, eh = emblem_lg.size
        e_copy = emblem_lg.copy()
        if alpha < 0.99:
            a = e_copy.split()[3].point(lambda p: int(p * alpha))
            e_copy.putalpha(a)
        out.paste(e_copy, (cx - ew // 2, y_cursor), e_copy)
        y_cursor += eh + 32

    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # 3. Subtitle
    sub = shot.get("subtitle", "КЫРГЫЗСТАНДЫН АТАЙЫН КҮЧТӨРҮ")
    f_sub = fonts.get("bold", 28)
    sb = d.textbbox((0, 0), sub, font=f_sub)
    draw_text_shadow(d, (cx - (sb[2] - sb[0]) // 2, y_cursor), sub, f_sub, (220, 226, 236, int(235 * alpha)), (0, 0, 0, int(180 * alpha)), 2)
    y_cursor += 50

    # 4. Bold Gold Motto
    motto = shot.get("motto", "БИР ЭЛ • БИР КҮЧ • БИР МЕКЕН")
    f_motto = fonts.get("bold", 42)
    mb = d.textbbox((0, 0), motto, font=f_motto)
    draw_text_shadow(d, (cx - (mb[2] - mb[0]) // 2, y_cursor), motto, f_motto, (248, 206, 78, int(255 * alpha)), (0, 0, 0, int(210 * alpha)), 3)
    y_cursor += 78

    # 5. Decorative crimson-gold divider
    div_w = int(260 * u)
    d.rounded_rectangle([cx - div_w // 2, y_cursor, cx + div_w // 2, y_cursor + 4], radius=2, fill=(232, 28, 52, int(220 * alpha)))
    y_cursor += 44

    # 6. Interactive CTA Pill (drives comments!)
    cta = shot.get("cta", "")
    if cta:
        f_cta = fonts.get("bold", 26)
        cta_lines = textwrap.wrap(cta, width=30)
        lh = 36
        pill_h = len(cta_lines) * lh + 32
        pill_w = 780
        px0, px1 = cx - pill_w // 2, cx + pill_w // 2
        d.rounded_rectangle(
            [px0, y_cursor, px1, y_cursor + pill_h],
            radius=20,
            fill=(24, 30, 42, int(215 * alpha)),
            outline=(245, 200, 74, int(220 * alpha)),
            width=2,
        )
        ly = y_cursor + 16
        for ln in cta_lines:
            lb = d.textbbox((0, 0), ln, font=f_cta)
            d.text((cx - (lb[2] - lb[0]) // 2, ly), ln, font=f_cta, fill=(255, 255, 255, int(250 * alpha)))
            ly += lh
        y_cursor += pill_h + 36

    # 7. Channel Handle
    handle = shot.get("handle", "@KyrgyzCombat")
    f_h = fonts.get("bold", 34)
    hb = d.textbbox((0, 0), handle, font=f_h)
    draw_text_shadow(d, (cx - (hb[2] - hb[0]) // 2, min(y_cursor, 1390)), handle, f_h, (245, 200, 74, int(245 * alpha)), (0, 0, 0, int(190 * alpha)), 2)

    return Image.alpha_composite(out, ov)


# ---------------------------------------------------------------------------
# Transitions
# ---------------------------------------------------------------------------
def blend_transition(prev_rgb: np.ndarray, curr_rgb: np.ndarray, mode: str, t_norm: float) -> np.ndarray:
    u = clamp(t_norm)
    if mode == "crossfade":
        e = ease_in_out_cubic(u)
        return np.clip(prev_rgb.astype(np.float32) * (1.0 - e) + curr_rgb.astype(np.float32) * e, 0, 255).astype(np.uint8)
    if mode == "whip_flash":
        # Bright golden-white impact flash decaying cleanly into new shot
        flash = (1.0 - u) ** 2.2 * 0.72
        tint = np.array([255.0, 240.0, 205.0], dtype=np.float32)
        out = curr_rgb.astype(np.float32) * (1.0 - flash) + tint * flash
        return np.clip(out, 0, 255).astype(np.uint8)
    if mode == "scan_wipe":
        h, w, _ = curr_rgb.shape
        split = int(w * ease_in_out_cubic(u))
        out = prev_rgb.copy()
        if split > 0:
            out[:, :split] = curr_rgb[:, :split]
        # Glowing tactical gold scanline at split edge
        x0 = max(0, split - 6)
        x1 = min(w, split + 6)
        if x1 > x0:
            out[:, x0:x1] = np.clip(out[:, x0:x1].astype(np.float32) * 0.35 + np.array([248, 206, 78]) * 0.65, 0, 255).astype(np.uint8)
        return out
    return curr_rgb


# ---------------------------------------------------------------------------
# Main Render Pipeline
# ---------------------------------------------------------------------------
def render_project(project_path: str, audio_path: str | None, out_mp4: str) -> None:
    base_dir = os.path.dirname(os.path.abspath(project_path))
    with open(project_path, "r", encoding="utf-8") as f:
        proj = json.load(f)

    w = int(proj.get("width", 1080))
    h = int(proj.get("height", 1920))
    fps = int(proj.get("fps", 30))
    grade_name = proj.get("grade", "tactical-dark")
    grain = float(proj.get("grain", 0.014))
    show_prog = bool(proj.get("show_progress_bar", True))
    show_ret = bool(proj.get("show_reticle", True))
    shots = proj["shots"]

    fonts = FontKit()
    grader = CinemaGrader(w, h, grade_name, grain)

    global_emblem_path = resolve_path(base_dir, proj.get("emblem"))
    hud_emblem = load_circular_emblem(global_emblem_path, diameter=110)
    outro_emblem = load_circular_emblem(global_emblem_path, diameter=190)
    flag_img = render_kyrgyz_flag(width=350, height=210)

    total_frames = sum(max(1, int(round(float(s["duration"]) * fps))) for s in shots)
    print(f"[render_reel] Rendering {len(shots)} shots -> {total_frames} frames ({total_frames / fps:.2f}s) @ {w}x{h} {fps}fps [{grade_name}]")

    # Spawn FFmpeg encoder pipe
    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    ff_cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{w}x{h}", "-r", str(fps),
        "-i", "pipe:0",
    ]
    if audio_path and os.path.exists(audio_path):
        ff_cmd += ["-i", audio_path, "-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac", "-b:a", "192k", "-shortest"]
    ff_cmd += [
        "-c:v", "libx264", "-preset", "medium", "-crf", "19",
        "-maxrate", "12M", "-bufsize", "24M",
        "-profile:v", "high", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        out_mp4,
    ]
    proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    prev_tail_rgb: np.ndarray | None = None
    global_frame = 0
    rng = np.random.default_rng(77)

    try:
        for s_idx, shot in enumerate(shots):
            stype = shot.get("type", "clip")
            dur = float(shot["duration"])
            n_f = max(1, int(round(dur * fps)))
            trans = shot.get("transition", "none")
            trans_frames = 10 if trans == "crossfade" else (8 if trans == "scan_wipe" else (6 if trans in ("whip_flash", "hard_punch") else 0))

            z0 = float(shot.get("zoom_start", 1.0))
            z1 = float(shot.get("zoom_end", 1.06))
            px_end = float(shot.get("pan_x", 0.0))
            py_end = float(shot.get("pan_y", 0.0))
            shake_amt = float(shot.get("shake", 0.0))

            # Prepare source frames
            clip_frames: list[np.ndarray] | None = None
            still_base: np.ndarray | None = None
            if stype == "clip":
                src_p = resolve_path(base_dir, shot["src"])
                if not src_p or not os.path.exists(src_p):
                    raise FileNotFoundError(f"Shot {s_idx}: missing clip {src_p}")
                clip_frames = load_clip_frames(
                    src_p,
                    float(shot.get("start", 0.0)),
                    dur,
                    fps,
                    w,
                    h,
                    float(shot.get("speed", 1.0)),
                )
            elif stype == "image":
                src_p = resolve_path(base_dir, shot["src"])
                if not src_p or not os.path.exists(src_p):
                    raise FileNotFoundError(f"Shot {s_idx}: missing image {src_p}")
                still_base = load_still_base(src_p, w, h)

            shot_emblem = hud_emblem
            if shot.get("emblem") and stype != "outro":
                shot_emblem = load_circular_emblem(resolve_path(base_dir, shot["emblem"]), diameter=110)
            shot_outro_emb = outro_emblem
            if shot.get("emblem") and stype == "outro":
                shot_outro_emb = load_circular_emblem(resolve_path(base_dir, shot["emblem"]), diameter=190)

            print(f"  Shot {s_idx + 1}/{len(shots)} [{stype}] {dur:.1f}s ({n_f}f) trans={trans}")

            for f_i in range(n_f):
                t_norm = f_i / max(1, n_f - 1)
                shot_t = f_i / fps

                # Impact zoom-punch on hard_punch/whip_flash entry
                punch_zoom = 0.0
                if trans in ("hard_punch", "whip_flash") and f_i < 8:
                    punch_zoom = 0.075 * ((1.0 - f_i / 8.0) ** 2)

                # Micro camera shake at shot impact
                sx = sy = 0
                if shake_amt > 0.0 and f_i < 10:
                    decay = (1.0 - f_i / 10.0) ** 1.6
                    sx = int(round(rng.uniform(-16, 16) * shake_amt * decay))
                    sy = int(round(rng.uniform(-16, 16) * shake_amt * decay))

                cur_zoom = z0 + (z1 - z0) * t_norm + punch_zoom
                cur_px = px_end * (t_norm - 0.5)
                cur_py = py_end * (t_norm - 0.5)

                if stype == "clip" and clip_frames is not None:
                    raw_rgb = crop_zoom_frame(clip_frames[f_i], w, h, cur_zoom, cur_px, cur_py, sx, sy)
                    graded = grader.process(raw_rgb)
                elif stype == "image" and still_base is not None:
                    raw_rgb = crop_zoom_frame(still_base, w, h, cur_zoom, cur_px, cur_py, sx, sy)
                    graded = grader.process(raw_rgb)
                else:
                    graded = render_outro_bg(w, h, t_norm)

                # Apply transition from previous shot
                if prev_tail_rgb is not None and trans_frames > 0 and f_i < trans_frames:
                    graded = blend_transition(prev_tail_rgb, graded, trans, f_i / trans_frames)

                # Composite HUD & Typography overlays
                rgba = Image.fromarray(graded).convert("RGBA")
                g_prog = global_frame / max(1, total_frames - 1)

                if stype != "outro":
                    rgba = draw_hud_chrome(
                        rgba,
                        fonts,
                        g_prog,
                        shot.get("chapter"),
                        shot.get("telemetry"),
                        shot_emblem,
                        show_prog,
                        show_ret,
                        shot_t,
                    )
                    if shot.get("hook"):
                        rgba = draw_hook_overlay(rgba, fonts, shot["hook"], shot_t, dur)
                    if shot.get("card"):
                        rgba = draw_glass_card(rgba, fonts, shot["card"], shot_t, dur)
                    if shot.get("quote"):
                        rgba = draw_quote_overlay(rgba, fonts, shot["quote"], shot_t, dur)
                else:
                    rgba = draw_outro_overlay(rgba, fonts, shot, flag_img, shot_outro_emb, shot_t, dur)

                final_rgb = np.asarray(rgba.convert("RGB"))
                proc.stdin.write(final_rgb.tobytes())
                prev_tail_rgb = final_rgb
                global_frame += 1

        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg exited with code {rc}")
    except Exception:
        proc.kill()
        raise

    print(f"[render_reel] Done -> {out_mp4}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Render 1080x1920 KyrgyzCombat Reel from project.json")
    ap.add_argument("project", help="Path to project.json")
    ap.add_argument("--audio", default=None, help="Path to master audio WAV/MP3")
    ap.add_argument("--out", required=True, help="Output MP4 path")
    args = ap.parse_args()
    render_project(args.project, args.audio, args.out)


if __name__ == "__main__":
    main()
