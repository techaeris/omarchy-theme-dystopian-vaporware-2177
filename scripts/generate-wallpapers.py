#!/usr/bin/env python3
"""Generate native 2880x1800 (16:10) industrial concrete & high-voltage neon WebP
wallpapers for "Dystopian Vaporware 2177" (`dystopian-vaporware-2177`) Omarchy 4.6+ theme.

Architecture:
  - Strict aspect-ratio containment: zero cropping, stretching, or distortion of
    any original artwork (landscape and portrait plates preserve exact native ratio).
  - Wet-asphalt (#0e1015) backdrop with subtle soft film grain and faint concrete
    architectural grid/texture, fading smoothly to pure #0e1015 along the outer 36px
    perimeter for seamless multi-monitor edge extension via scripts/adapt-wallpapers.sh.
  - Crisp dark-slate inner bezel (#232732) with thin electric-cyan (#2ed8d8) and
    weathered-steel (#687082 / #ced4e0) corner registration ticks, subtle neon status
    pips (Cyan #2ed8d8, Magenta #d948b8, Acid Green #5cd645, Sodium Yellow #f2cf3d),
    and clean vertical side rails ("DYSTOPIAN VAPORWARE // 2177" on the left rail,
    plate number + status pips on the right rail).
  - Portrait plates (if present) anchor to alternating left/right sides with
    vertically-centered metadata in the opposite open space.
  - Output: crisp WebP (-quality 82, stripped EXIF/ICC metadata) plus README preview
    thumbnails and hero showcase banner in assets/.

Usage:
  uv run --with pillow --with numpy python3 scripts/generate-wallpapers.py \
      --source-dir "$HOME/Pictures/Dystopian Vaporware 2177" \
      --output-dir backgrounds \
      --assets-dir assets
"""

from __future__ import annotations

import argparse
import concurrent.futures
import io
import json
import subprocess
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

WIDTH = 2880
HEIGHT = 1800
WEBP_QUALITY = 82

# Dystopian Vaporware 2177 — Wet Asphalt & High-Voltage Neon Palette
BG_ASPHALT = (14, 16, 21)          # #0e1015 Wet Asphalt
DEEP_ALLEY = (9, 10, 14)           # #090a0e Deep Alley Shadow
CONCRETE = (35, 39, 50)            # #232732 Weathered Concrete
NEON_VIOLET = (46, 29, 54)         # #2e1d36 Neon Haze Violet
DAMP_SLATE = (104, 112, 130)       # #687082 Damp Slate
RAIN_MIST = (206, 212, 224)        # #ced4e0 Rain Mist
FLUOR_WHITE = (240, 244, 250)      # #f0f4fa Fluorescent White
ELECTRIC_CYAN = (46, 216, 216)     # #2ed8d8 Electric Aqua Tube
BRIGHT_CYAN = (94, 242, 242)       # #5ef2f2 Bright Electric Aqua
VAPOR_MAGENTA = (217, 72, 184)     # #d948b8 Hot Vapor Magenta
BRIGHT_MAGENTA = (245, 108, 216)   # #f56cd8 Bright Vapor Magenta
ACID_GREEN = (92, 214, 69)         # #5cd645 Acid Matrix Green
SODIUM_YELLOW = (242, 207, 61)     # #f2cf3d Sodium Street Yellow
SKYLINE_BLUE = (77, 136, 255)      # #4d88ff Skyline Searchlight Blue
ROSE_CRIMSON = (232, 72, 110)      # #e8486e Rose-Crimson Neon

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}


@dataclass(frozen=True)
class PlateJob:
    plate_num: int
    total_plates: int
    src_path: Path
    out_filename: str
    preview_filename: str
    title: str
    subtitle: str
    is_portrait: bool = False
    portrait_side: str | None = None


def build_jobs(source_dir: Path, manifest_path: Path | None = None) -> list[PlateJob]:
    files = sorted(p for p in source_dir.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTS)
    matched: list[tuple[Path, str, str, str]] = []
    used: set[Path] = set()

    if manifest_path and manifest_path.is_file():
        entries = json.loads(manifest_path.read_text(encoding="utf-8"))
        by_name = {p.name: p for p in files}
        for item in entries:
            fname = item.get("file", "")
            p = by_name.get(fname)
            if p and p not in used:
                matched.append((p, item["slug"], item["title"], item["subtitle"]))
                used.add(p)

    # Append any remaining images cleanly
    extra_num = len(matched) + 1
    for p in files:
        if p not in used:
            slug = "".join(c if c.isalnum() else "-" for c in p.stem.lower()).strip("-")
            while "--" in slug:
                slug = slug.replace("--", "-")
            matched.append((p, slug[:42] or f"sector-{extra_num:02d}", f"Sector {extra_num:02d}", "DYSTOPIAN VAPORWARE  •  2177"))
            extra_num += 1

    total = len(matched)
    jobs: list[PlateJob] = []
    portrait_counter = 0
    for num, (p, slug, title, subtitle) in enumerate(matched, 1):
        with Image.open(p) as im:
            sw, sh = im.size
        is_port = sh > sw
        side: str | None = None
        if is_port:
            side = "left" if (portrait_counter % 2 == 0) else "right"
            portrait_counter += 1
        jobs.append(
            PlateJob(
                plate_num=num,
                total_plates=total,
                src_path=p,
                out_filename=f"{num:02d}-{slug}.webp",
                preview_filename=f"preview-{num:02d}-{slug}.webp",
                title=title,
                subtitle=subtitle,
                is_portrait=is_port,
                portrait_side=side,
            )
        )
    return jobs


def resolve_font_path(candidates: list[str], fallback_pattern: str) -> str:
    for name in candidates:
        try:
            out = subprocess.check_output(
                ["fc-match", "-f", "%{file}\n%{family}", name],
                text=True,
                stderr=subprocess.DEVNULL,
            ).strip().splitlines()
            if len(out) >= 2 and Path(out[0]).is_file():
                base = name.split(":")[0].lower()
                if base in out[1].lower():
                    return out[0]
        except Exception:
            continue
    return subprocess.check_output(
        ["fc-match", "-f", "%{file}", fallback_pattern],
        text=True,
        stderr=subprocess.DEVNULL,
    ).strip()


class FontBank:
    def __init__(self) -> None:
        self.sans_bold = resolve_font_path(
            ["Space Grotesk:style=Bold", "Inter:style=Bold", "Adwaita Sans:style=Bold", "DejaVu Sans:style=Bold"],
            "sans:bold",
        )
        self.mono_reg = resolve_font_path(
            ["JetBrainsMono Nerd Font:style=Regular", "Adwaita Mono:style=Regular", "Liberation Mono:style=Regular"],
            "monospace",
        )
        self.mono_bold = resolve_font_path(
            ["JetBrainsMono Nerd Font:style=Bold", "Adwaita Mono:style=Bold", "Liberation Mono:style=Bold"],
            "monospace:bold",
        )
        self._cache: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}

    def get(self, kind: str, size: int) -> ImageFont.FreeTypeFont:
        key = (kind, size)
        if key not in self._cache:
            path = getattr(self, kind)
            self._cache[key] = ImageFont.truetype(path, size)
        return self._cache[key]


def build_wet_asphalt_backdrop() -> Image.Image:
    """Create a 2880x1800 wet-asphalt (#0e1015) backdrop with subtle soft film grain,
    faint brutalist concrete panel seams, and very understated cyan/magenta atmospheric
    haze, settling smoothly to 100% pure #0e1015 on the outer 36px perimeter for
    seamless multi-monitor edge extension."""
    rng = np.random.default_rng(21770406)

    yy, xx = np.mgrid[0:HEIGHT, 0:WIDTH].astype(np.float32)
    nx = (xx / (WIDTH - 1)) * 2.0 - 1.0
    ny = (yy / (HEIGHT - 1)) * 2.0 - 1.0

    # Faint cyan glow upper-left and magenta haze lower-right (very subtle architectural ambiance)
    cyan_haze = np.exp(-(((nx + 0.55) * 1.1) ** 2 + ((ny + 0.35) * 1.25) ** 2) * 1.6)
    mag_haze = np.exp(-(((nx - 0.55) * 1.1) ** 2 + ((ny - 0.35) * 1.25) ** 2) * 1.6)

    def smooth_noise(h_small: int, w_small: int) -> np.ndarray:
        grid = rng.uniform(0.0, 1.0, (h_small, w_small)).astype(np.float32)
        im = Image.fromarray((grid * 255).astype(np.uint8), mode="L")
        im = im.resize((WIDTH, HEIGHT), Image.Resampling.BICUBIC)
        return np.asarray(im, dtype=np.float32) / 255.0

    coarse = smooth_noise(28, 44)
    medium = smooth_noise(112, 180)
    fine_grain = rng.normal(0.0, 1.0, (HEIGHT, WIDTH)).astype(np.float32)
    concrete_tex = coarse * 0.55 + medium * 0.45

    # Faint architectural concrete slab grid (every 180px) + micro scanline rhythm
    grid_x = ((xx.astype(np.int32) % 180) == 0).astype(np.float32)
    grid_y = ((yy.astype(np.int32) % 180) == 0).astype(np.float32)
    arch_grid = np.clip(grid_x + grid_y, 0.0, 1.0) * 4.5
    scanlines = ((yy.astype(np.int32) % 4) == 0).astype(np.float32) * -1.1

    # Outer 44px smooth perimeter feather so outer 36px is exact #0e1015
    edge_x = np.minimum(xx, (WIDTH - 1) - xx)
    edge_y = np.minimum(yy, (HEIGHT - 1) - yy)
    edge_dist = np.minimum(edge_x, edge_y)
    inner_mask = np.clip((edge_dist - 36.0) / 88.0, 0.0, 1.0)
    inner_mask = inner_mask * inner_mask * (3.0 - 2.0 * inner_mask)

    base = np.zeros((HEIGHT, WIDTH, 3), dtype=np.float32)
    cyan_tint = (18.0, 34.0, 42.0)
    mag_tint = (32.0, 18.0, 38.0)

    for c in range(3):
        c_delta = (cyan_tint[c] - BG_ASPHALT[c]) * cyan_haze * 0.55
        m_delta = (mag_tint[c] - BG_ASPHALT[c]) * mag_haze * 0.55
        tex_delta = (concrete_tex - 0.5) * 9.0 + fine_grain * 2.4 + arch_grid + scanlines
        base[:, :, c] = BG_ASPHALT[c] + (c_delta + m_delta + tex_delta) * inner_mask

    arr = np.clip(np.rint(base), 0, 255).astype(np.uint8)
    return Image.fromarray(arr, mode="RGB").convert("RGBA")


def reg_tick_corner(scale: float = 1.0, accent: str = "#2ed8d8") -> str:
    """Precision industrial corner registration L-bracket + steel crosshair ticks."""
    return f"""
    <g transform="scale({scale})">
      <!-- Weathered steel backing L-bracket -->
      <path d="M 0,58 L 0,0 L 58,0" fill="none" stroke="#687082" stroke-opacity="0.72" stroke-width="2.0" stroke-linecap="square"/>
      <!-- High-voltage electric corner registration tick -->
      <path d="M 0,30 L 0,0 L 30,0" fill="none" stroke="{accent}" stroke-width="2.6" stroke-linecap="square"/>
      <!-- Precision inner registration notch -->
      <line x1="8" y1="8" x2="18" y2="8" stroke="#ced4e0" stroke-opacity="0.58" stroke-width="1.2"/>
      <line x1="8" y1="8" x2="8" y2="18" stroke="#ced4e0" stroke-opacity="0.58" stroke-width="1.2"/>
      <!-- Industrial micro calibration marks -->
      <line x1="40" y1="0" x2="40" y2="6" stroke="{accent}" stroke-opacity="0.78" stroke-width="1.3"/>
      <line x1="0" y1="40" x2="6" y2="40" stroke="{accent}" stroke-opacity="0.78" stroke-width="1.3"/>
      <rect x="6" y="6" width="3.5" height="3.5" fill="{accent}"/>
    </g>
    """


def render_industrial_frame_svg(
    art_x: int,
    art_y: int,
    art_w: int,
    art_h: int,
    is_portrait: bool,
    text_cx: float | None = None,
) -> Image.Image:
    """Render full 2880x1800 transparent RGBA industrial concrete/neon framing
    overlay via rsvg-convert."""
    # Outer architectural registration bounds (keeps pure #0e1015 outer margin)
    ox0, oy0, ox1, oy1 = 56, 52, WIDTH - 56, HEIGHT - 52
    ow = ox1 - ox0
    oh = oy1 - oy0

    # Crisp dark-slate inner bezel (#232732) tightly framing the artwork
    pad = 12
    fx0, fy0 = art_x - pad, art_y - pad
    fx1, fy1 = art_x + art_w + pad, art_y + art_h + pad
    fw, fh = fx1 - fx0, fy1 - fy0

    portrait_wings = ""
    if is_portrait and text_cx is not None:
        cy = HEIGHT / 2.0
        portrait_wings = f"""
        <!-- Faint industrial target reticle behind open-side portrait metadata -->
        <g opacity="0.24">
          <circle cx="{text_cx:.1f}" cy="{cy:.1f}" r="285" fill="none" stroke="#2ed8d8" stroke-width="1.4" stroke-dasharray="10 8"/>
          <circle cx="{text_cx:.1f}" cy="{cy:.1f}" r="215" fill="none" stroke="#687082" stroke-width="1.2"/>
          <path d="M {text_cx - 315:.1f},{cy - 90:.1f} A 330,330 0 0,0 {text_cx - 315:.1f},{cy + 90:.1f}"
                fill="none" stroke="#2ed8d8" stroke-width="2.2"/>
          <path d="M {text_cx + 315:.1f},{cy - 90:.1f} A 330,330 0 0,1 {text_cx + 315:.1f},{cy + 90:.1f}"
                fill="none" stroke="#d948b8" stroke-width="2.2"/>
          <line x1="{text_cx:.1f}" y1="{cy - 340:.1f}" x2="{text_cx:.1f}" y2="{cy - 215:.1f}" stroke="#2ed8d8" stroke-width="1.2"/>
          <line x1="{text_cx:.1f}" y1="{cy + 215:.1f}" x2="{text_cx:.1f}" y2="{cy + 340:.1f}" stroke="#d948b8" stroke-width="1.2"/>
        </g>

        <!-- Cyber-neon divider & status pips in open portrait space -->
        <g>
          <rect x="{text_cx - 320:.1f}" y="{cy + 20:.1f}" width="640" height="2.2" fill="url(#cyberNeonBar)"/>
          <rect x="{text_cx - 8:.1f}" y="{cy + 14:.1f}" width="16" height="14" fill="#090a0e" stroke="#2ed8d8" stroke-width="1.5"/>
          <rect x="{text_cx - 3:.1f}" y="{cy + 18:.1f}" width="6" height="6" fill="#5ef2f2"/>
          <line x1="{text_cx - 120:.1f}" y1="{cy + 122:.1f}" x2="{text_cx - 48:.1f}" y2="{cy + 122:.1f}" stroke="#687082" stroke-opacity="0.6" stroke-width="1.2"/>
          <line x1="{text_cx + 48:.1f}" y1="{cy + 122:.1f}" x2="{text_cx + 120:.1f}" y2="{cy + 122:.1f}" stroke="#687082" stroke-opacity="0.6" stroke-width="1.2"/>
          <rect x="{text_cx - 34:.1f}" y="{cy + 117:.1f}" width="10" height="10" rx="1" fill="#2ed8d8"/>
          <rect x="{text_cx - 15:.1f}" y="{cy + 117:.1f}" width="10" height="10" rx="1" fill="#d948b8"/>
          <rect x="{text_cx + 4:.1f}"  y="{cy + 117:.1f}" width="10" height="10" rx="1" fill="#5cd645"/>
          <rect x="{text_cx + 23:.1f}" y="{cy + 117:.1f}" width="10" height="10" rx="1" fill="#f2cf3d"/>
        </g>
        """

    bottom_divider_svg = ""
    if not is_portrait:
        bottom_divider_svg = f"""
  <!-- Cyber-neon industrial divider bar above bottom plate title -->
  <rect x="{WIDTH // 2 - 420}" y="{fy1 + 32}" width="840" height="2" fill="url(#cyberNeonBar)"/>
  <rect x="{WIDTH // 2 - 8}" y="{fy1 + 27}" width="16" height="12" fill="#090a0e" stroke="#2ed8d8" stroke-width="1.5"/>
  <rect x="{WIDTH // 2 - 3}" y="{fy1 + 30}" width="6" height="6" fill="#2ed8d8"/>
        """

    outer_tl = reg_tick_corner(1.0, "#2ed8d8")
    outer_tr = reg_tick_corner(1.0, "#2ed8d8")
    outer_bl = reg_tick_corner(1.0, "#d948b8")
    outer_br = reg_tick_corner(1.0, "#5cd645")
    inner_tick_c = reg_tick_corner(0.68, "#2ed8d8")
    inner_tick_m = reg_tick_corner(0.68, "#d948b8")

    svg = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">
  <defs>
    <linearGradient id="cyberNeonBar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#2ed8d8" stop-opacity="0.08"/>
      <stop offset="22%" stop-color="#2ed8d8" stop-opacity="0.90"/>
      <stop offset="50%" stop-color="#d948b8" stop-opacity="0.95"/>
      <stop offset="78%" stop-color="#5cd645" stop-opacity="0.90"/>
      <stop offset="100%" stop-color="#5cd645" stop-opacity="0.08"/>
    </linearGradient>
    <linearGradient id="slateBezel" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#353b4a"/>
      <stop offset="48%" stop-color="#232732"/>
      <stop offset="100%" stop-color="#191c24"/>
    </linearGradient>
  </defs>

  {portrait_wings}

  <!-- OUTER ARCHITECTURAL HAIRLINE FRAME -->
  <rect x="{ox0}" y="{oy0}" width="{ow}" height="{oh}" fill="none" stroke="#232732" stroke-width="2.0"/>
  <rect x="{ox0 + 7}" y="{oy0 + 7}" width="{ow - 14}" height="{oh - 14}" fill="none" stroke="#687082" stroke-opacity="0.32" stroke-width="1.0"/>

  <!-- Outer 4 Corner Registration Ticks (Cyan top, Magenta/Acid Green bottom) -->
  <g transform="translate({ox0},{oy0})">{outer_tl}</g>
  <g transform="translate({ox1},{oy0}) scale(-1,1)">{outer_tr}</g>
  <g transform="translate({ox0},{oy1}) scale(1,-1)">{outer_bl}</g>
  <g transform="translate({ox1},{oy1}) scale(-1,-1)">{outer_br}</g>

  <!-- Top & Bottom Center Registration Notches -->
  <g transform="translate({WIDTH // 2},{oy0})">
    <line x1="-140" y1="0" x2="-22" y2="0" stroke="#2ed8d8" stroke-opacity="0.65" stroke-width="2.0"/>
    <line x1="22" y1="0" x2="140" y2="0" stroke="#d948b8" stroke-opacity="0.65" stroke-width="2.0"/>
    <rect x="-14" y="-5" width="28" height="10" fill="#090a0e" stroke="#2ed8d8" stroke-width="1.4"/>
    <rect x="-6" y="-2" width="12" height="4" fill="#2ed8d8"/>
  </g>
  <g transform="translate({WIDTH // 2},{oy1})">
    <line x1="-140" y1="0" x2="-22" y2="0" stroke="#2ed8d8" stroke-opacity="0.55" stroke-width="1.8"/>
    <line x1="22" y1="0" x2="140" y2="0" stroke="#5cd645" stroke-opacity="0.55" stroke-width="1.8"/>
    <rect x="-14" y="-5" width="28" height="10" fill="#090a0e" stroke="#687082" stroke-width="1.4"/>
    <rect x="-4" y="-2" width="8" height="4" fill="#d948b8"/>
  </g>

  <!-- INNER DARK-SLATE (#232732) INDUSTRIAL BEZEL AROUND ARTWORK (Zero overlap on artwork) -->
  <rect x="{fx0 - 4}" y="{fy0 - 4}" width="{fw + 8}" height="{fh + 8}" fill="none" stroke="#090a0e" stroke-width="5.0"/>
  <rect x="{fx0}" y="{fy0}" width="{fw}" height="{fh}" fill="none" stroke="url(#slateBezel)" stroke-width="10.0"/>
  <!-- Fine weathered-steel outer lip + electric-cyan hairline inner rebate -->
  <rect x="{fx0 - 5}" y="{fy0 - 5}" width="{fw + 10}" height="{fh + 10}" fill="none" stroke="#687082" stroke-opacity="0.58" stroke-width="1.2"/>
  <rect x="{art_x - 2}" y="{art_y - 2}" width="{art_w + 4}" height="{art_h + 4}" fill="none" stroke="#090a0e" stroke-width="3.2"/>
  <rect x="{art_x - 1}" y="{art_y - 1}" width="{art_w + 2}" height="{art_h + 2}" fill="none" stroke="#2ed8d8" stroke-opacity="0.62" stroke-width="1.2"/>

  <!-- Inner Bezel Corner Registration Ticks (anchored outside artwork perimeter) -->
  <g transform="translate({fx0 - 9},{fy0 - 9})">{inner_tick_c}</g>
  <g transform="translate({fx1 + 9},{fy0 - 9}) scale(-1,1)">{inner_tick_c}</g>
  <g transform="translate({fx0 - 9},{fy1 + 9}) scale(1,-1)">{inner_tick_m}</g>
  <g transform="translate({fx1 + 9},{fy1 + 9}) scale(-1,-1)">{inner_tick_m}</g>

  {bottom_divider_svg}

  <!-- Left Side Rail Structural Guide Rules -->
  <line x1="114" y1="320" x2="114" y2="560" stroke="#232732" stroke-width="2.0"/>
  <line x1="114" y1="320" x2="114" y2="395" stroke="#2ed8d8" stroke-opacity="0.80" stroke-width="2.0"/>
  <line x1="114" y1="1240" x2="114" y2="1480" stroke="#232732" stroke-width="2.0"/>
  <line x1="114" y1="1405" x2="114" y2="1480" stroke="#d948b8" stroke-opacity="0.80" stroke-width="2.0"/>
  <rect x="110" y="308" width="8" height="8" fill="#090a0e" stroke="#2ed8d8" stroke-width="1.4"/>
  <rect x="110" y="1484" width="8" height="8" fill="#090a0e" stroke="#d948b8" stroke-width="1.4"/>

  <!-- Right Side Rail Structural Guide Rules & Neon Status Pips -->
  <line x1="{WIDTH - 114}" y1="320" x2="{WIDTH - 114}" y2="615" stroke="#232732" stroke-width="2.0"/>
  <line x1="{WIDTH - 114}" y1="320" x2="{WIDTH - 114}" y2="395" stroke="#2ed8d8" stroke-opacity="0.80" stroke-width="2.0"/>
  <line x1="{WIDTH - 114}" y1="1205" x2="{WIDTH - 114}" y2="1480" stroke="#232732" stroke-width="2.0"/>
  <line x1="{WIDTH - 114}" y1="1405" x2="{WIDTH - 114}" y2="1480" stroke="#5cd645" stroke-opacity="0.80" stroke-width="2.0"/>
  <rect x="{WIDTH - 118}" y="308" width="8" height="8" fill="#090a0e" stroke="#2ed8d8" stroke-width="1.4"/>
  <rect x="{WIDTH - 118}" y="1484" width="8" height="8" fill="#090a0e" stroke="#5cd645" stroke-width="1.4"/>

  <!-- High-Voltage Neon Status Pips on Right Rail (Cyan, Magenta, Acid Green, Sodium Yellow) -->
  <g transform="translate({WIDTH - 114}, 1058)">
    <rect x="-6" y="0"  width="12" height="12" rx="1.5" fill="#2ed8d8" stroke="#090a0e" stroke-width="1.4"/>
    <rect x="-6" y="24" width="12" height="12" rx="1.5" fill="#d948b8" stroke="#090a0e" stroke-width="1.4"/>
    <rect x="-6" y="48" width="12" height="12" rx="1.5" fill="#5cd645" stroke="#090a0e" stroke-width="1.4"/>
    <rect x="-6" y="72" width="12" height="12" rx="1.5" fill="#f2cf3d" stroke="#090a0e" stroke-width="1.4"/>
  </g>
</svg>
"""
    png_bytes = subprocess.check_output(
        ["rsvg-convert", "-w", str(WIDTH), "-h", str(HEIGHT)],
        input=svg.encode("utf-8"),
    )
    return Image.open(io.BytesIO(png_bytes)).convert("RGBA")


def draw_vertical_text(
    canvas: Image.Image,
    text: str,
    font: ImageFont.FreeTypeFont,
    color: tuple[int, int, int, int],
    cx: int,
    cy: int,
    rotate_deg: int = 90,
    letter_spacing: int = 4,
) -> None:
    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    widths = [dummy.textlength(ch, font=font) for ch in text]
    total_w = int(sum(widths) + letter_spacing * max(0, len(text) - 1)) + 20
    bbox = font.getbbox("Ag")
    line_h = (bbox[3] - bbox[1]) + 20

    strip = Image.new("RGBA", (total_w, line_h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(strip)
    x = 10.0
    for ch, w in zip(text, widths):
        sd.text((x, 8), ch, font=font, fill=color)
        x += w + letter_spacing

    rot = strip.rotate(rotate_deg, expand=True, resample=Image.Resampling.BICUBIC)
    canvas.alpha_composite(rot, (cx - rot.width // 2, cy - rot.height // 2))


def draw_tracked_centered(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    color: tuple[int, int, int, int],
    cx: float,
    y: float,
    spacing: float = 0.0,
) -> None:
    if spacing == 0.0:
        w = draw.textlength(text, font=font)
        draw.text((cx - w / 2.0, y), text, font=font, fill=color)
        return
    widths = [draw.textlength(ch, font=font) for ch in text]
    total = sum(widths) + spacing * max(0, len(text) - 1)
    x = cx - total / 2.0
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=color)
        x += w + spacing


def render_single_plate(
    job: PlateJob,
    backdrop: Image.Image,
    out_dir: Path,
    assets_dir: Path,
    fonts: FontBank,
) -> tuple[PlateJob, Path, Path, int]:
    """Composite one 2880x1800 industrial concrete/neon WebP wallpaper + README thumbnail."""
    canvas = backdrop.copy()

    with Image.open(job.src_path) as raw:
        art = raw.convert("RGB")
        sw, sh = art.size

    is_portrait = sh > sw
    text_cx: float | None = None

    if is_portrait:
        side = job.portrait_side or "left"
        max_w = 1120
        max_h = 1480
        scale = min(max_w / sw, max_h / sh)
        nw = max(1, int(round(sw * scale)))
        nh = max(1, int(round(sh * scale)))
        art_resized = art.resize((nw, nh), Image.Resampling.LANCZOS)

        edge_pad = 276
        if side == "left":
            art_x = edge_pad
            open_left = art_x + nw + 38
            open_right = WIDTH - 200
            text_cx = (open_left + open_right) / 2.0
        else:
            art_x = WIDTH - edge_pad - nw
            open_left = 200
            open_right = art_x - 38
            text_cx = (open_left + open_right) / 2.0
        art_y = (HEIGHT - nh) // 2
    else:
        # Strict 16:10 aspect containment inside clean industrial rails & bottom plaque
        max_w = 2368
        max_h = 1400
        scale = min(max_w / sw, max_h / sh)
        nw = max(1, int(round(sw * scale)))
        nh = max(1, int(round(sh * scale)))
        art_resized = art.resize((nw, nh), Image.Resampling.LANCZOS)

        art_x = (WIDTH - nw) // 2
        art_y = 114 + (max_h - nh) // 2

    # Soft cast drop shadow beneath the framed artwork
    shadow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rectangle(
        [art_x - 18, art_y - 14, art_x + nw + 18, art_y + nh + 24],
        fill=(4, 5, 8, 195),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=20))
    canvas.alpha_composite(shadow)

    # Paste artwork with zero distortion or cropping
    canvas.paste(art_resized, (art_x, art_y))

    # Composite full-res industrial concrete/neon framing overlay
    frame_overlay = render_industrial_frame_svg(
        art_x,
        art_y,
        nw,
        nh,
        is_portrait,
        text_cx=text_cx,
    )
    canvas.alpha_composite(frame_overlay)

    draw = ImageDraw.Draw(canvas)
    f_rail = fonts.get("mono_bold", 18)
    f_title = fonts.get("sans_bold", 40)
    f_port_title = fonts.get("sans_bold", 58)
    f_port_eyebrow = fonts.get("mono_bold", 18)
    f_port_sub = fonts.get("mono_reg", 20)
    f_sub = fonts.get("mono_reg", 17)
    f_colophon = fonts.get("mono_reg", 15)

    # Left rail: subtle vertical "DYSTOPIAN VAPORWARE // 2177"
    draw_vertical_text(
        canvas,
        "DYSTOPIAN VAPORWARE // 2177",
        f_rail,
        (*RAIN_MIST, 185),
        cx=114,
        cy=HEIGHT // 2,
        rotate_deg=90,
        letter_spacing=4,
    )

    # Right rail: Plate number above neon status pips
    draw_vertical_text(
        canvas,
        f"PLATE {job.plate_num:02d} OF {job.total_plates:02d}",
        f_rail,
        (*ELECTRIC_CYAN, 220),
        cx=WIDTH - 114,
        cy=835,
        rotate_deg=-90,
        letter_spacing=4,
    )

    if is_portrait and text_cx is not None:
        cy = HEIGHT / 2.0
        draw_tracked_centered(
            draw,
            f"DYSTOPIAN VAPORWARE 2177  •  PLATE {job.plate_num:02d} OF {job.total_plates:02d}",
            f_port_eyebrow,
            (*ELECTRIC_CYAN, 235),
            cx=text_cx,
            y=cy - 134,
            spacing=3.0,
        )
        draw_tracked_centered(
            draw,
            job.title.upper(),
            f_port_title,
            (*FLUOR_WHITE, 252),
            cx=text_cx,
            y=cy - 78,
            spacing=5.0,
        )
        draw_tracked_centered(
            draw,
            f"PLATE {job.plate_num:02d}  //  {job.subtitle}",
            f_port_sub,
            (*BRIGHT_MAGENTA, 230),
            cx=text_cx,
            y=cy + 56,
            spacing=2.4,
        )
    else:
        fy1 = art_y + nh + 12
        title_y = fy1 + 48
        sub_y = title_y + 52

        draw_tracked_centered(
            draw,
            job.title.upper(),
            f_title,
            (*FLUOR_WHITE, 248),
            cx=WIDTH / 2.0,
            y=title_y,
            spacing=4.8,
        )
        draw_tracked_centered(
            draw,
            f"PLATE {job.plate_num:02d}  //  {job.subtitle}",
            f_sub,
            (*ELECTRIC_CYAN, 225),
            cx=WIDTH / 2.0,
            y=sub_y,
            spacing=2.4,
        )

    # Bottom-left palette signature & bottom-right Techaeris colophon
    draw.text((130, HEIGHT - 102), "#0E1015  •  #2ED8D8  •  #D948B8  •  #5CD645  •  #F2CF3D", font=f_colophon, fill=(*DAMP_SLATE, 210))
    colophon = "built by TECHAERIS"
    cw = draw.textlength(colophon, font=f_colophon)
    draw.text((WIDTH - 130 - cw, HEIGHT - 102), colophon, font=f_colophon, fill=(*DAMP_SLATE, 210))

    # Save master 2880x1800 WebP (quality 82, stripped EXIF/ICC metadata)
    out_rgb = canvas.convert("RGB")
    out_path = out_dir / job.out_filename
    out_rgb.save(out_path, format="WEBP", quality=WEBP_QUALITY, method=6)

    # Save crisp 960x600 README preview thumbnail in assets/
    prev_path = assets_dir / job.preview_filename
    thumb = out_rgb.resize((960, 600), Image.Resampling.LANCZOS)
    thumb.save(prev_path, format="WEBP", quality=80, method=5)

    return job, out_path, prev_path, out_path.stat().st_size


def render_hero_banner(
    hero_wall_path: Path,
    assets_dir: Path,
    fonts: FontBank,
    total_plates: int,
) -> Path:
    """Render a crisp 1600x680 README hero showcase banner."""
    W, H = 1600, 680
    with Image.open(hero_wall_path) as im:
        bg = im.convert("RGB").resize((W, int(W * 1800 / 2880)), Image.Resampling.LANCZOS)
        top = (bg.height - H) // 2
        hero = bg.crop((0, top, W, top + H)).convert("RGBA")

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for y in range(H):
        t = abs((y / H) - 0.5) * 2.0
        alpha = int(42 + 168 * (t ** 1.6))
        od.line([(0, y), (W, y)], fill=(9, 10, 14, alpha))

    # Central dark wet-asphalt HUD band with cyber-neon rules
    od.rectangle([0, H // 2 - 122, W, H // 2 + 126], fill=(14, 16, 21, 188))
    od.line([(72, H // 2 - 122), (W // 2, H // 2 - 122)], fill=(*ELECTRIC_CYAN, 230), width=2)
    od.line([(W // 2, H // 2 - 122), (W - 72, H // 2 - 122)], fill=(*VAPOR_MAGENTA, 230), width=2)
    od.line([(72, H // 2 + 126), (W // 2, H // 2 + 126)], fill=(*VAPOR_MAGENTA, 230), width=2)
    od.line([(W // 2, H // 2 + 126), (W - 72, H // 2 + 126)], fill=(*ACID_GREEN, 230), width=2)

    # Outer industrial registration frame
    od.rectangle([14, 14, W - 14, H - 14], outline=(*CONCRETE, 235), width=3)
    od.rectangle([22, 22, W - 22, H - 22], outline=(*ELECTRIC_CYAN, 195), width=1)
    for (cx, cy, dx, dy, col) in [
        (14, 14, 1, 1, ELECTRIC_CYAN),
        (W - 14, 14, -1, 1, ELECTRIC_CYAN),
        (14, H - 14, 1, -1, VAPOR_MAGENTA),
        (W - 14, H - 14, -1, -1, ACID_GREEN),
    ]:
        od.line([(cx, cy + dy * 34), (cx, cy), (cx + dx * 34, cy)], fill=(*col, 250), width=3)
    hero.alpha_composite(overlay)

    draw = ImageDraw.Draw(hero)
    f_eyebrow = fonts.get("mono_bold", 17)
    f_title = fonts.get("sans_bold", 68)
    f_sub = fonts.get("mono_reg", 19)

    draw_tracked_centered(draw, "OMARCHY 4.6+  •  HYPRLAND  •  WET ASPHALT & HIGH-VOLTAGE NEON", f_eyebrow, (*ELECTRIC_CYAN, 245), W / 2, H // 2 - 98, spacing=3.0)
    # Subtle chromatic cyan/magenta ghost offsets behind Fluorescent White title
    draw_tracked_centered(draw, "DYSTOPIAN VAPORWARE 2177", f_title, (*ELECTRIC_CYAN, 90), W / 2 - 2.5, H // 2 - 54, spacing=4.5)
    draw_tracked_centered(draw, "DYSTOPIAN VAPORWARE 2177", f_title, (*VAPOR_MAGENTA, 90), W / 2 + 2.5, H // 2 - 54, spacing=4.5)
    draw_tracked_centered(draw, "DYSTOPIAN VAPORWARE 2177", f_title, (*FLUOR_WHITE, 255), W / 2, H // 2 - 54, spacing=4.5)
    draw_tracked_centered(draw, f"{total_plates} ORIGINAL 2880x1800 WALLPAPERS  //  VHS-2177 CURSORS  •  VAPOR LOCKSCREENS", f_sub, (*BRIGHT_MAGENTA, 245), W / 2, H // 2 + 48, spacing=1.8)

    swatches = [ELECTRIC_CYAN, VAPOR_MAGENTA, ACID_GREEN, SODIUM_YELLOW, SKYLINE_BLUE, ROSE_CRIMSON]
    sw_w, sw_gap = 42, 12
    start_x = W // 2 - (len(swatches) * sw_w + (len(swatches) - 1) * sw_gap) // 2
    for i, col in enumerate(swatches):
        x0 = start_x + i * (sw_w + sw_gap)
        draw.rectangle([x0, H // 2 + 92, x0 + sw_w, H // 2 + 100], fill=(*col, 255))

    out = assets_dir / "hero.webp"
    hero.convert("RGB").save(out, format="WEBP", quality=85, method=6)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Dystopian Vaporware 2177 Omarchy wallpapers.")
    parser.add_argument("--source-dir", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, default=None, help="Optional JSON catalog mapping source filenames to slugs/titles")
    parser.add_argument("--output-dir", type=Path, default=Path("backgrounds"))
    parser.add_argument("--assets-dir", type=Path, default=Path("assets"))
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    args.assets_dir.mkdir(parents=True, exist_ok=True)

    jobs = build_jobs(args.source_dir, args.manifest)
    if not jobs:
        raise SystemExit(f"No images found in {args.source_dir}")

    print(f"Building wet-asphalt (#0e1015) architectural backdrop ({WIDTH}x{HEIGHT})...")
    backdrop = build_wet_asphalt_backdrop()
    fonts = FontBank()

    print(f"Rendering {len(jobs)} industrial concrete/neon WebP wallpaper(s) with {args.workers} workers...")
    results: list[tuple[PlateJob, Path, Path, int]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = [
            pool.submit(render_single_plate, job, backdrop, args.output_dir, args.assets_dir, fonts)
            for job in jobs
        ]
        for fut in concurrent.futures.as_completed(futs):
            res = fut.result()
            results.append(res)
            j, out_p, _, sz = res
            side_note = f" [{j.portrait_side}]" if j.portrait_side else ""
            print(f"  [{j.plate_num:02d}/{j.total_plates:02d}]{side_note} {out_p.name} ({sz // 1024} KB) — {j.title}")

    results.sort(key=lambda r: r[0].plate_num)
    total_kb = sum(r[3] for r in results) // 1024
    hero_path = render_hero_banner(results[0][1], args.assets_dir, fonts, len(results))
    print(f"\nGenerated {len(results)} wallpapers ({total_kb / 1024:.2f} MB total) + hero banner -> {hero_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
