#!/usr/bin/env python3
"""Build the VHS-2177 dual XCursor (24/32/48px), native SVG Hyprcursor (.hlc)
pack, and Dystopian Vaporware 2177 cursor preview contact sheet (`assets/cursor-preview.webp`).

Designed for "Dystopian Vaporware 2177" (`dystopian-vaporware-2177`):
  - Sharp dark-asphalt geometric pointer (`#0e1015` Wet Asphalt fill,
    `#f0f4fa` Fluorescent White outer edge, `#2ed8d8` Electric Aqua cyan core accent)
  - 8-frame rotating high-voltage neon ring wait spinner (`wait` & `progress`)
    cycling through Electric Aqua (`#2ed8d8`), Hot Vapor Magenta (`#d948b8`),
    Acid Matrix Green (`#5cd645`), and Sodium Street Yellow (`#f2cf3d`)
  - Full 24-shape XCursor + Hyprcursor set with complete X11/Wayland symlinks
    (`default`, `left_ptr`, `pointer`, `text`, `wait`, `progress`, etc.) and strict
    file permissions (0755 dirs / 0644 files) for reliable Hyprland rendering

Requirements:
  - rsvg-convert (librsvg)
  - Pillow (`uv run --with pillow python3 cursors/build-cursors.py`)
"""

from __future__ import annotations

import math
import os
import struct
import subprocess
import tempfile
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

THEME_NAME = "VHS-2177"
THEME_COMMENT = "Dystopian Vaporware 2177 — Wet Asphalt geometric pointer & 8-frame cyber-neon ring cursor pack for Omarchy"

# Dystopian Vaporware 2177 Palette
BG_ASPHALT = "#0e1015"
DEEP_ALLEY = "#090a0e"
CONCRETE = "#232732"
NEON_VIOLET = "#2e1d36"
DAMP_SLATE = "#687082"
RAIN_MIST = "#ced4e0"
FLUOR_WHITE = "#f0f4fa"
ELECTRIC_CYAN = "#2ed8d8"
BRIGHT_CYAN = "#5ef2f2"
VAPOR_MAGENTA = "#d948b8"
BRIGHT_MAGENTA = "#f56cd8"
ACID_GREEN = "#5cd645"
BRIGHT_GREEN = "#7ef065"
SODIUM_YELLOW = "#f2cf3d"
BRIGHT_YELLOW = "#ffe066"
SKYLINE_BLUE = "#4d88ff"
ROSE_CRIMSON = "#e8486e"
BRIGHT_CRIMSON = "#ff6e91"

SIZES = (24, 32, 48)
FRAME_DELAY_MS = 85

OVERRIDES: dict[str, list[str]] = {
    "alias": ["3085a0e285430894940527032f8b26df", "dnd-link", "link"],
    "all-resize": ["all-scroll", "fleur", "size_all"],
    "col-resize": ["split_h"],
    "context-menu": ["dnd-ask"],
    "copy": ["1081e37283d90000800003c07f3ef6bf", "dnd-copy"],
    "crosshair": ["cross", "cross_reverse", "diamond_cross", "tcross"],
    "default": ["X_cursor", "arrow", "dnd-move", "left_ptr", "move", "top_left_arrow"],
    "ew-resize": ["e-resize", "h_double_arrow", "left_side", "right_side", "sb_h_double_arrow", "size_hor", "w-resize"],
    "grab": ["hand1", "openhand"],
    "grabbing": ["closedhand", "dnd-none"],
    "help": ["d9ce0ab605698f320427677b458ad60b", "question_arrow", "whats_this"],
    "nesw-resize": ["bottom_left_corner", "fd_double_arrow", "ne-resize", "size_bdiag", "sw-resize", "top_right_corner"],
    "not-allowed": ["03b6e0fcb3499374a867c041f52298f0", "crossed_circle", "forbidden", "no-drop"],
    "ns-resize": ["bottom_side", "n-resize", "s-resize", "sb_v_double_arrow", "size_ver", "top_side", "v_double_arrow"],
    "nwse-resize": ["bd_double_arrow", "bottom_right_corner", "nw-resize", "se-resize", "size_fdiag", "top_left_corner"],
    "pointer": ["9d800788f1b08800ae810202380a0822", "e29285e634086352946a0e7090d73106", "hand", "hand2", "pointing_hand"],
    "progress": ["08e8e1c95fe2fc01f976f1e063a24ccd", "3ecb610c1bf2410f44200f48c40d3599", "half-busy", "left_ptr_watch"],
    "row-resize": ["split_v"],
    "text": ["ibeam", "xterm"],
    "wait": ["watch"],
}

HOTSPOTS: dict[str, tuple[float, float]] = {
    "default": (3.0, 2.5),
    "pointer": (11.0, 3.0),
    "text": (16.0, 16.0),
    "vertical-text": (16.0, 16.0),
    "crosshair": (16.0, 16.0),
    "cell": (16.0, 16.0),
    "grab": (16.0, 14.0),
    "grabbing": (16.0, 15.0),
    "all-resize": (16.0, 16.0),
    "ew-resize": (16.0, 16.0),
    "ns-resize": (16.0, 16.0),
    "nwse-resize": (16.0, 16.0),
    "nesw-resize": (16.0, 16.0),
    "col-resize": (16.0, 16.0),
    "row-resize": (16.0, 16.0),
    "not-allowed": (16.0, 16.0),
    "help": (3.0, 2.5),
    "context-menu": (3.0, 2.5),
    "copy": (3.0, 2.5),
    "alias": (3.0, 2.5),
    "zoom-in": (14.0, 14.0),
    "zoom-out": (14.0, 14.0),
    "wait": (16.0, 16.0),
    "progress": (3.0, 2.5),
}


def svg_wrap(body: str) -> str:
    # Note: Keep SVGs clean and universally compatible with both librsvg (XCursor)
    # and Hyprcursor's cairo/librsvg renderer (avoid complex SVG filter primitives
    # that can cause rendering quirks on some HiDPI/Hyprcursor builds).
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">\n'
        "  <defs>\n"
        '    <linearGradient id="asphaltCore" x1="0%" y1="0%" x2="100%" y2="100%">\n'
        f'      <stop offset="0%" stop-color="{CONCRETE}"/>\n'
        f'      <stop offset="50%" stop-color="{BG_ASPHALT}"/>\n'
        f'      <stop offset="100%" stop-color="{DEEP_ALLEY}"/>\n'
        "    </linearGradient>\n"
        '    <linearGradient id="cyanPulse" x1="0%" y1="0%" x2="100%" y2="100%">\n'
        f'      <stop offset="0%" stop-color="{BRIGHT_CYAN}"/>\n'
        f'      <stop offset="100%" stop-color="{ELECTRIC_CYAN}"/>\n'
        "    </linearGradient>\n"
        "  </defs>\n"
        f"{body}\n"
        "</svg>\n"
    )


def geometric_vhs_pointer(scale: float = 1.0) -> str:
    """Sharp dark-asphalt geometric pointer:
    - #0e1015 Wet Asphalt polygonal chassis
    - #f0f4fa Fluorescent White razor outer outline
    - #2ed8d8 Electric Aqua cyan inner core circuit accent
    """
    tf = f' transform="scale({scale:.3f})"' if scale != 1.0 else ""
    pts = "3.0,2.5 5.2,24.8 10.9,19.4 15.2,28.5 18.2,27.1 13.9,18.0 22.2,16.2"
    return (
        f'  <g{tf}>\n'
        # Subtle dark drop silhouette for visibility on light surfaces
        f'    <polygon points="{pts}" transform="translate(0.7, 0.9)" fill="{DEEP_ALLEY}" fill-opacity="0.62"/>\n'
        # Crisp Fluorescent White outer edge
        f'    <polygon points="{pts}" fill="none" stroke="{FLUOR_WHITE}" stroke-width="2.4" stroke-linejoin="miter" stroke-miterlimit="3"/>\n'
        # Wet Asphalt geometric core
        f'    <polygon points="{pts}" fill="url(#asphaltCore)" stroke="{CONCRETE}" stroke-width="0.7" stroke-linejoin="miter" stroke-miterlimit="3"/>\n'
        # Electric Aqua cyan inner geometric core trace & bevel facet
        f'    <polygon points="5.1,5.6 6.8,19.8 10.7,16.1 17.8,14.6" fill="none" stroke="{ELECTRIC_CYAN}" stroke-width="1.35" stroke-linejoin="miter"/>\n'
        f'    <line x1="6.3" y1="6.8" x2="12.2" y2="16.2" stroke="{BRIGHT_CYAN}" stroke-width="1.2" stroke-linecap="square"/>\n'
        # High-voltage cyan core node & magenta tail pip
        f'    <rect x="11.2" y="15.0" width="2.8" height="2.8" fill="{BRIGHT_CYAN}" stroke="{DEEP_ALLEY}" stroke-width="0.5"/>\n'
        f'    <line x1="13.2" y1="20.6" x2="16.3" y2="26.6" stroke="{VAPOR_MAGENTA}" stroke-width="1.3" stroke-linecap="square"/>\n'
        # Needle tip glint
        f'    <polygon points="3.0,2.5 5.8,4.6 4.2,6.0" fill="{FLUOR_WHITE}"/>\n'
        "  </g>"
    )


def neon_ring_spinner_svg(cx: float, cy: float, r: float, frame_idx: int) -> str:
    """1 of 8 frames of a rotating high-voltage neon ring wait spinner cycling
    between Electric Aqua (#2ed8d8), Hot Vapor Magenta (#d948b8), Acid Matrix
    Green (#5cd645), and Sodium Street Yellow (#f2cf3d)."""
    angle = frame_idx * 45.0
    palette = [ELECTRIC_CYAN, VAPOR_MAGENTA, ACID_GREEN, SODIUM_YELLOW]
    lead_color = palette[frame_idx % 4]
    r_inner = r * 0.62

    def arc_path(rad: float, deg0: float, deg1: float) -> str:
        a0, a1 = math.radians(deg0), math.radians(deg1)
        x0, y0 = cx + rad * math.cos(a0), cy + rad * math.sin(a0)
        x1, y1 = cx + rad * math.cos(a1), cy + rad * math.sin(a1)
        large = 1 if (deg1 - deg0) > 180 else 0
        return f"M {x0:.2f},{y0:.2f} A {rad:.2f},{rad:.2f} 0 {large},1 {x1:.2f},{y1:.2f}"

    # 4 rotating neon quadrant arcs (Cyan, Magenta, Acid Green, Sodium Yellow)
    arcs = []
    for k, col in enumerate(palette):
        a_start = angle + k * 90.0 + 8.0
        a_end = angle + (k + 1) * 90.0 - 12.0
        arcs.append(
            f'    <path d="{arc_path(r, a_start, a_end)}" fill="none" stroke="{col}" stroke-width="2.35" stroke-linecap="round"/>'
        )

    # Counter-rotating inner tracking arc in the active cycle color
    inner_arc = arc_path(r_inner, -angle, -angle + 220.0)

    # Leading bright fluorescent node
    lead_a = math.radians(angle + 78.0)
    lx, ly = cx + r * math.cos(lead_a), cy + r * math.sin(lead_a)

    # Outer precision registration notches
    ticks = []
    for k in range(4):
        ta = math.radians(k * 90.0)
        x0, y0 = cx + (r + 1.1) * math.cos(ta), cy + (r + 1.1) * math.sin(ta)
        x1, y1 = cx + (r + 2.6) * math.cos(ta), cy + (r + 2.6) * math.sin(ta)
        ticks.append(
            f'    <line x1="{x0:.2f}" y1="{y0:.2f}" x2="{x1:.2f}" y2="{y1:.2f}" stroke="{FLUOR_WHITE}" stroke-width="1.15" stroke-linecap="square"/>'
        )

    d = r * 0.26
    diamond = f"{cx:.2f},{cy - d:.2f} {cx + d:.2f},{cy:.2f} {cx:.2f},{cy + d:.2f} {cx - d:.2f},{cy:.2f}"

    return (
        "  <g>\n"
        # Wet Asphalt disc backing with Fluorescent White rim for instant contrast
        f'    <circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r + 1.7:.2f}" fill="{BG_ASPHALT}" fill-opacity="0.94" stroke="{FLUOR_WHITE}" stroke-width="0.95"/>\n'
        f'    <circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="none" stroke="{CONCRETE}" stroke-width="1.4"/>\n'
        + "\n".join(ticks) + "\n"
        + "\n".join(arcs) + "\n"
        f'    <path d="{inner_arc}" fill="none" stroke="{lead_color}" stroke-opacity="0.88" stroke-width="1.3" stroke-linecap="round"/>\n'
        f'    <circle cx="{lx:.2f}" cy="{ly:.2f}" r="1.65" fill="{FLUOR_WHITE}" stroke="{lead_color}" stroke-width="0.7"/>\n'
        f'    <polygon points="{diamond}" fill="{lead_color}" stroke="{FLUOR_WHITE}" stroke-width="0.55"/>\n'
        "  </g>"
    )


def arrow_double_svg(angle_deg: float, accent: str = ELECTRIC_CYAN) -> str:
    return (
        f'  <g transform="rotate({angle_deg} 16 16)">\n'
        f'    <path d="M 3.5,16 L 10.5,10.5 L 10.5,13.6 L 21.5,13.6 L 21.5,10.5 L 28.5,16 L 21.5,21.5 L 21.5,18.4 L 10.5,18.4 L 10.5,21.5 Z" '
        f'fill="url(#asphaltCore)" stroke="{FLUOR_WHITE}" stroke-width="1.8" stroke-linejoin="miter"/>\n'
        f'    <rect x="14.2" y="14.2" width="3.6" height="3.6" fill="{accent}"/>\n'
        "  </g>"
    )


def split_resize_svg(angle_deg: float) -> str:
    return (
        f'  <g transform="rotate({angle_deg} 16 16)">\n'
        f'    <rect x="14.2" y="4.5" width="3.6" height="23" rx="0.5" fill="{BG_ASPHALT}" stroke="{ELECTRIC_CYAN}" stroke-width="1.4"/>\n'
        f'    <polygon points="3.5,16 11,11 11,21" fill="url(#asphaltCore)" stroke="{FLUOR_WHITE}" stroke-width="1.5" stroke-linejoin="miter"/>\n'
        f'    <polygon points="28.5,16 21,11 21,21" fill="url(#asphaltCore)" stroke="{FLUOR_WHITE}" stroke-width="1.5" stroke-linejoin="miter"/>\n'
        "  </g>"
    )


def badge_on_pointer(badge_body: str) -> str:
    return geometric_vhs_pointer(0.85) + "\n" + badge_body


def build_svg_map() -> dict[str, list[str]]:
    svgs: dict[str, list[str]] = {}

    svgs["default"] = [svg_wrap(geometric_vhs_pointer())]

    # Cybernetic pointing hand
    svgs["pointer"] = [svg_wrap(
        f'  <path d="M 11,3.2 C 12.6,3.2 13.4,4.4 13.4,6 L 13.4,12.5 L 15.6,11.6 C 17,11.6 17.8,12.5 18,13.6 '
        f'L 20.1,12.9 C 21.5,12.9 22.4,13.8 22.5,15 L 24.4,14.8 C 25.6,15 26.3,16 26.3,17.4 L 25.7,22.8 '
        f'C 25.3,26.2 22.5,28.5 18.8,28.5 L 13.8,28.5 C 10.9,28.5 8.8,26.8 7.5,24.2 L 4.8,18.8 '
        f'C 4.1,17.3 4.8,15.8 6.3,15.5 C 7.5,15.3 8.4,16 9.1,17.2 L 9.1,6 C 9.1,4.4 9.7,3.2 11,3.2 Z" '
        f'fill="url(#asphaltCore)" stroke="{FLUOR_WHITE}" stroke-width="1.9" stroke-linejoin="round"/>\n'
        f'  <line x1="11.2" y1="6.4" x2="11.2" y2="15.0" stroke="{ELECTRIC_CYAN}" stroke-width="1.35" stroke-linecap="square"/>\n'
        f'  <line x1="12.2" y1="24.6" x2="21.4" y2="24.6" stroke="{VAPOR_MAGENTA}" stroke-width="1.45" stroke-linecap="square"/>'
    )]

    # Neon CRT I-beam
    svgs["text"] = [svg_wrap(
        f'  <path d="M 10.5,4.5 L 21.5,4.5 M 10.5,27.5 L 21.5,27.5 M 16,4.5 L 16,27.5" '
        f'fill="none" stroke="{DEEP_ALLEY}" stroke-width="4.6" stroke-linecap="square"/>\n'
        f'  <path d="M 10.5,4.5 L 21.5,4.5 M 10.5,27.5 L 21.5,27.5 M 16,4.5 L 16,27.5" '
        f'fill="none" stroke="{FLUOR_WHITE}" stroke-width="1.9" stroke-linecap="square"/>\n'
        f'  <line x1="12.8" y1="16" x2="19.2" y2="16" stroke="{ELECTRIC_CYAN}" stroke-width="1.7" stroke-linecap="square"/>'
    )]

    svgs["vertical-text"] = [svg_wrap(
        f'  <g transform="rotate(90 16 16)">\n'
        f'    <path d="M 10.5,4.5 L 21.5,4.5 M 10.5,27.5 L 21.5,27.5 M 16,4.5 L 16,27.5" '
        f'fill="none" stroke="{DEEP_ALLEY}" stroke-width="4.6" stroke-linecap="square"/>\n'
        f'    <path d="M 10.5,4.5 L 21.5,4.5 M 10.5,27.5 L 21.5,27.5 M 16,4.5 L 16,27.5" '
        f'fill="none" stroke="{FLUOR_WHITE}" stroke-width="1.9" stroke-linecap="square"/>\n'
        f'    <line x1="12.8" y1="16" x2="19.2" y2="16" stroke="{ELECTRIC_CYAN}" stroke-width="1.7" stroke-linecap="square"/>\n'
        "  </g>"
    )]

    # Cyber-optic reticle crosshair
    svgs["crosshair"] = [svg_wrap(
        f'  <circle cx="16" cy="16" r="7.5" fill="none" stroke="{DEEP_ALLEY}" stroke-width="3.2"/>\n'
        f'  <circle cx="16" cy="16" r="7.5" fill="none" stroke="{ELECTRIC_CYAN}" stroke-width="1.45"/>\n'
        f'  <path d="M 16,3.5 L 16,11.5 M 16,20.5 L 16,28.5 M 3.5,16 L 11.5,16 M 20.5,16 L 28.5,16" '
        f'stroke="{DEEP_ALLEY}" stroke-width="3.8" stroke-linecap="square"/>\n'
        f'  <path d="M 16,3.5 L 16,11.5 M 16,20.5 L 16,28.5 M 3.5,16 L 11.5,16 M 20.5,16 L 28.5,16" '
        f'stroke="{FLUOR_WHITE}" stroke-width="1.65" stroke-linecap="square"/>\n'
        f'  <rect x="14.5" y="14.5" width="3.0" height="3.0" fill="{VAPOR_MAGENTA}"/>'
    )]

    svgs["cell"] = [svg_wrap(
        f'  <path d="M 13,4.5 H 19 V 13 H 27.5 V 19 H 19 V 27.5 H 13 V 19 H 4.5 V 13 H 13 Z" '
        f'fill="url(#asphaltCore)" stroke="{FLUOR_WHITE}" stroke-width="1.75" stroke-linejoin="miter"/>\n'
        f'  <rect x="14.2" y="14.2" width="3.6" height="3.6" fill="{ACID_GREEN}"/>'
    )]

    # Open grab hand
    svgs["grab"] = [svg_wrap(
        f'  <path d="M 10,12 L 10,7.5 C 10,6.3 12.2,6.3 12.2,7.5 L 12.2,12 L 13.8,6.5 C 13.8,5.3 16.2,5.3 16.2,6.5 '
        f'L 16.2,12 L 17.8,7.2 C 17.8,6 20.2,6 20.2,7.2 L 20.2,12.5 L 21.8,9.5 C 21.8,8.4 24,8.6 24,10 L 24,19 '
        f'C 24,23.5 21,26.8 16.5,26.8 L 13.5,26.8 C 9.8,26.8 7.5,24.2 6.8,20.5 L 5.8,14.8 C 5.6,13.4 7.6,12.6 8.6,14 Z" '
        f'fill="url(#asphaltCore)" stroke="{FLUOR_WHITE}" stroke-width="1.85" stroke-linejoin="round"/>\n'
        f'  <line x1="11" y1="22.8" x2="20.5" y2="22.8" stroke="{ELECTRIC_CYAN}" stroke-width="1.45" stroke-linecap="square"/>'
    )]

    # Closed grab fist
    svgs["grabbing"] = [svg_wrap(
        f'  <path d="M 8.5,14.5 C 8.5,11.2 11,10 13.2,11 C 14.5,9.8 17.5,9.8 18.8,11 C 21,10.2 23.5,11.6 23.5,14.5 '
        f'L 23.5,20 C 23.5,24.2 20.5,26.8 16.2,26.8 L 13.8,26.8 C 10,26.8 8,24 8,20 Z" '
        f'fill="url(#asphaltCore)" stroke="{FLUOR_WHITE}" stroke-width="1.9" stroke-linejoin="round"/>\n'
        f'  <line x1="11.5" y1="22.4" x2="20" y2="22.4" stroke="{VAPOR_MAGENTA}" stroke-width="1.55" stroke-linecap="square"/>'
    )]

    # 4-way HUD compass move
    svgs["all-resize"] = [svg_wrap(
        f'  <path d="M 16,3 L 20.5,8.5 H 17.8 V 14.2 H 23.5 V 11.5 L 29,16 L 23.5,20.5 V 17.8 H 17.8 V 23.5 H 20.5 '
        f'L 16,29 L 11.5,23.5 H 14.2 V 17.8 H 8.5 V 20.5 L 3,16 L 8.5,11.5 V 14.2 H 14.2 V 8.5 H 11.5 Z" '
        f'fill="url(#asphaltCore)" stroke="{FLUOR_WHITE}" stroke-width="1.65" stroke-linejoin="miter"/>\n'
        f'  <rect x="14" y="14" width="4" height="4" fill="{ELECTRIC_CYAN}"/>'
    )]

    svgs["ew-resize"] = [svg_wrap(arrow_double_svg(0, ELECTRIC_CYAN))]
    svgs["ns-resize"] = [svg_wrap(arrow_double_svg(90, ELECTRIC_CYAN))]
    svgs["nwse-resize"] = [svg_wrap(arrow_double_svg(45, VAPOR_MAGENTA))]
    svgs["nesw-resize"] = [svg_wrap(arrow_double_svg(-45, VAPOR_MAGENTA))]
    svgs["col-resize"] = [svg_wrap(split_resize_svg(0))]
    svgs["row-resize"] = [svg_wrap(split_resize_svg(90))]

    # Rose-Crimson Neon not-allowed
    svgs["not-allowed"] = [svg_wrap(
        f'  <circle cx="16" cy="16" r="10.2" fill="{BG_ASPHALT}" stroke="{FLUOR_WHITE}" stroke-width="1.85"/>\n'
        f'  <circle cx="16" cy="16" r="8.2" fill="none" stroke="{ROSE_CRIMSON}" stroke-width="2.2"/>\n'
        f'  <line x1="10.2" y1="10.2" x2="21.8" y2="21.8" stroke="{BRIGHT_CRIMSON}" stroke-width="2.4" stroke-linecap="round"/>'
    )]

    # Help badge
    svgs["help"] = [svg_wrap(badge_on_pointer(
        f'  <circle cx="22.5" cy="23.5" r="6.4" fill="{BG_ASPHALT}" stroke="{SODIUM_YELLOW}" stroke-width="1.65"/>\n'
        f'  <text x="22.5" y="27.2" text-anchor="middle" font-family="monospace" font-weight="bold" font-size="10.5" fill="{FLUOR_WHITE}">?</text>'
    ))]

    # Context menu badge
    svgs["context-menu"] = [svg_wrap(badge_on_pointer(
        f'  <rect x="17" y="18.2" width="11.5" height="10.5" rx="1.2" fill="{BG_ASPHALT}" stroke="{ELECTRIC_CYAN}" stroke-width="1.45"/>\n'
        f'  <line x1="19.5" y1="21.2" x2="26" y2="21.2" stroke="{FLUOR_WHITE}" stroke-width="1.2" stroke-linecap="square"/>\n'
        f'  <line x1="19.5" y1="23.5" x2="26" y2="23.5" stroke="{VAPOR_MAGENTA}" stroke-width="1.2" stroke-linecap="square"/>\n'
        f'  <line x1="19.5" y1="25.8" x2="24.5" y2="25.8" stroke="{ACID_GREEN}" stroke-width="1.2" stroke-linecap="square"/>'
    ))]

    # Copy badge
    svgs["copy"] = [svg_wrap(badge_on_pointer(
        f'  <circle cx="22.5" cy="23.5" r="6.2" fill="{BG_ASPHALT}" stroke="{ACID_GREEN}" stroke-width="1.65"/>\n'
        f'  <path d="M 22.5,20.2 V 26.8 M 19.2,23.5 H 25.8" stroke="{FLUOR_WHITE}" stroke-width="1.8" stroke-linecap="square"/>'
    ))]

    # Alias / link badge
    svgs["alias"] = [svg_wrap(badge_on_pointer(
        f'  <circle cx="22.5" cy="23.5" r="6.2" fill="{BG_ASPHALT}" stroke="{VAPOR_MAGENTA}" stroke-width="1.65"/>\n'
        f'  <path d="M 19.8,25.8 C 20,22.8 21.8,21.4 25.0,21.4 M 23.0,19.6 L 25.4,21.4 L 23.0,23.2" '
        f'fill="none" stroke="{FLUOR_WHITE}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
    ))]

    # Zoom-in / Zoom-out
    for zname, plus in [("zoom-in", True), ("zoom-out", False)]:
        vert = f'<line x1="13.5" y1="10.4" x2="13.5" y2="16.6" stroke="{BRIGHT_CYAN}" stroke-width="1.75" stroke-linecap="square"/>' if plus else ""
        svgs[zname] = [svg_wrap(
            f'  <line x1="19.5" y1="19.5" x2="27.2" y2="27.2" stroke="{FLUOR_WHITE}" stroke-width="4.0" stroke-linecap="round"/>\n'
            f'  <line x1="19.5" y1="19.5" x2="27.2" y2="27.2" stroke="{VAPOR_MAGENTA}" stroke-width="2.0" stroke-linecap="round"/>\n'
            f'  <circle cx="13.5" cy="13.5" r="8.2" fill="{BG_ASPHALT}" stroke="{FLUOR_WHITE}" stroke-width="1.85"/>\n'
            f'  <circle cx="13.5" cy="13.5" r="6.6" fill="none" stroke="{ELECTRIC_CYAN}" stroke-width="1.05"/>\n'
            f'  <line x1="10.4" y1="13.5" x2="16.6" y2="13.5" stroke="{BRIGHT_CYAN}" stroke-width="1.75" stroke-linecap="square"/>\n'
            f'  {vert}'
        )]

    # 8-frame rotating neon ring wait spinner (Cyan / Magenta / Acid Green / Sodium Yellow)
    svgs["wait"] = [svg_wrap(neon_ring_spinner_svg(16.0, 16.0, 10.2, i)) for i in range(8)]
    # 8-frame progress (geometric pointer + rotating neon ring badge)
    svgs["progress"] = [
        svg_wrap(badge_on_pointer(neon_ring_spinner_svg(22.2, 23.2, 6.0, i)))
        for i in range(8)
    ]

    return svgs


def render_svg_to_rgba(svg_text: str, size: int, tmp_dir: Path) -> Image.Image:
    svg_path = tmp_dir / "icon.svg"
    png_path = tmp_dir / f"icon_{size}.png"
    svg_path.write_text(svg_text, encoding="utf-8")
    subprocess.run(
        ["rsvg-convert", "-w", str(size), "-h", str(size), str(svg_path), "-o", str(png_path)],
        check=True,
    )
    with Image.open(png_path) as im:
        return im.convert("RGBA")


def write_xcursor(out_path: Path, frames: list[tuple[int, int, int, int, Image.Image]]) -> None:
    """Write standard Xcursor binary file (premultiplied ARGB little-endian)."""
    ntoc = len(frames)
    toc_entries = bytearray()
    chunks = bytearray()
    cursor_pos = 16 + ntoc * 12

    for size, hx, hy, delay, img in frames:
        w, h = img.size
        rgba = img.tobytes("raw", "RGBA")
        pixels = bytearray(w * h * 4)
        for i in range(0, len(rgba), 4):
            r, g, b, a = rgba[i], rgba[i + 1], rgba[i + 2], rgba[i + 3]
            pr = (r * a + 127) // 255
            pg = (g * a + 127) // 255
            pb = (b * a + 127) // 255
            pixels[i] = pb
            pixels[i + 1] = pg
            pixels[i + 2] = pr
            pixels[i + 3] = a

        toc_entries += struct.pack("<III", 0xFFFD0002, size, cursor_pos)
        chunks += struct.pack("<9I", 36, 0xFFFD0002, size, 1, w, h, hx, hy, delay)
        chunks += pixels
        cursor_pos += 36 + len(pixels)

    header = struct.pack("<4sIII", b"Xcur", 16, 0x10000, ntoc)
    out_path.write_bytes(header + toc_entries + chunks)


def write_hlc(
    out_path: Path,
    name: str,
    svg_frames: list[str],
    hx_norm: float,
    hy_norm: float,
    overrides: list[str],
) -> None:
    """Package a native SVG Hyprcursor (.hlc) zip archive."""
    meta_lines = [
        "resize_algorithm = none",
        f"hotspot_x = {hx_norm:.4f}",
        f"hotspot_y = {hy_norm:.4f}",
    ]
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        if len(svg_frames) == 1:
            fname = f"{name}.svg"
            meta_lines.append(f"define_size = 0, {fname}")
            zf.writestr(fname, svg_frames[0])
        else:
            for idx, frame in enumerate(svg_frames):
                fname = f"{name}_{idx:02d}.svg"
                meta_lines.append(f"define_size = 0, {fname}, {FRAME_DELAY_MS}")
                zf.writestr(fname, frame)
        for ov in overrides:
            meta_lines.append(f"define_override = {ov}")
        zf.writestr("meta.hl", "\n".join(meta_lines) + "\n")


def resolve_font(pattern: str) -> str:
    return subprocess.check_output(["fc-match", "-f", "%{file}", pattern], text=True).strip()


def render_cursor_preview_sheet(svg_map: dict[str, list[str]], out_path: Path, tmp_dir: Path) -> None:
    """Render a Wet Asphalt & High-Voltage Neon cursor contact sheet."""
    W, H = 1600, 820
    bg = (14, 16, 21)          # #0e1015 Wet Asphalt
    surf = (9, 10, 14)         # #090a0e Deep Alley Shadow
    card_bg = (22, 25, 34)     # deep slate well
    sel = (46, 29, 54)         # #2e1d36 Neon Haze Violet
    raised = (35, 39, 50)      # #232732 Weathered Concrete
    slate = (104, 112, 130)    # #687082 Damp Slate
    mist = (206, 212, 224)     # #ced4e0 Rain Mist
    white = (240, 244, 250)    # #f0f4fa Fluorescent White
    cyan = (46, 216, 216)      # #2ed8d8 Electric Aqua
    magenta = (217, 72, 184)   # #d948b8 Hot Vapor Magenta
    green = (92, 214, 69)      # #5cd645 Acid Matrix Green
    yellow = (242, 207, 61)    # #f2cf3d Sodium Street Yellow

    img = Image.new("RGBA", (W, H), (*bg, 255))
    draw = ImageDraw.Draw(img)

    # Industrial concrete & cyber-neon frame
    draw.rectangle([14, 14, W - 14, H - 14], outline=(*raised, 240), width=2)
    draw.rectangle([22, 22, W - 22, H - 22], outline=(*slate, 140), width=1)
    for (cx, cy, dx, dy, col) in [
        (14, 14, 1, 1, cyan),
        (W - 14, 14, -1, 1, cyan),
        (14, H - 14, 1, -1, magenta),
        (W - 14, H - 14, -1, -1, green),
    ]:
        draw.line([(cx, cy + dy * 30), (cx, cy), (cx + dx * 30, cy)], fill=(*col, 250), width=3)

    f_sans_path = resolve_font("sans:bold")
    f_bold_path = resolve_font("JetBrainsMono Nerd Font:style=Bold")
    f_reg_path = resolve_font("JetBrainsMono Nerd Font:style=Regular")
    f_title = ImageFont.truetype(f_sans_path, 40)
    f_sub = ImageFont.truetype(f_reg_path, 14)
    f_badge = ImageFont.truetype(f_bold_path, 13)
    f_name = ImageFont.truetype(f_bold_path, 13)
    f_desc = ImageFont.truetype(f_reg_path, 11)
    f_sec = ImageFont.truetype(f_bold_path, 14)

    # Header
    draw.text((48, 36), "VHS-2177", font=f_title, fill=(*white, 255))
    draw.text((48, 86), "CUSTOM CURSOR PACK  //  DYSTOPIAN VAPORWARE 2177  •  #0E1015", font=f_sub, fill=(*cyan, 240))

    # Spec badge
    bx0, by0, bx1, by1 = 1020, 46, 1552, 84
    draw.rectangle([bx0, by0, bx1, by1], fill=(*surf, 255), outline=(*cyan, 190), width=1)
    draw.rectangle([bx0, by0, bx0 + 4, by1], fill=(*cyan, 255))
    draw.rectangle([bx1 - 4, by0, bx1, by1], fill=(*magenta, 255))
    draw.text((bx0 + 18, by0 + 11), "XCURSOR 24/32/48px  •  HYPRCURSOR .HLC  •  94 ALIASES", font=f_badge, fill=(*white, 255))

    # Cyber-neon divider
    draw.line([(48, 114), (W // 2 - 14, 114)], fill=(*cyan, 220), width=1)
    draw.line([(W // 2 + 14, 114), (W - 48, 114)], fill=(*magenta, 220), width=1)
    draw.rectangle([W // 2 - 5, 109, W // 2 + 5, 119], outline=(*green, 245), fill=(*surf, 255))

    grid_items = [
        ("default", "Asphalt Vector"),
        ("pointer", "Cyber Hand"),
        ("text", "CRT I-Beam"),
        ("crosshair", "Optic Reticle"),
        ("grab", "Open Grip"),
        ("grabbing", "Locked Grip"),
        ("all-resize", "4-Way HUD"),
        ("not-allowed", "Crimson Ban"),
        ("ew-resize", "Resize H"),
        ("ns-resize", "Resize V"),
        ("nwse-resize", "Resize NW-SE"),
        ("nesw-resize", "Resize NE-SW"),
        ("col-resize", "Split Col"),
        ("row-resize", "Split Row"),
        ("help", "Signal Help"),
        ("progress", "Vector + Ring"),
    ]

    cols = 8
    margin_x = 48
    gap_x = 14
    card_w = (W - 2 * margin_x - (cols - 1) * gap_x) // cols
    card_h = 178
    row_ys = [136, 330]
    row_accents = [cyan, magenta, green, yellow]

    for idx, (cname, cdesc) in enumerate(grid_items):
        r = idx // cols
        c = idx % cols
        x0 = margin_x + c * (card_w + gap_x)
        y0 = row_ys[r]
        x1 = x0 + card_w
        y1 = y0 + card_h

        draw.rectangle([x0, y0, x1, y1], fill=(*surf, 250), outline=(*raised, 240), width=1)
        top_accent = row_accents[(r * 2 + c) % 4]
        draw.line([(x0, y0), (x1, y0)], fill=(*top_accent, 225), width=2)

        sx0, sy0, sx1, sy1 = x0 + 12, y0 + 12, x1 - 12, y0 + 122
        draw.rectangle([sx0, sy0, sx1, sy1], fill=(*card_bg, 255), outline=(*sel, 240), width=1)

        icon = render_svg_to_rgba(svg_map[cname][0], 84, tmp_dir)
        img.alpha_composite(icon, ((sx0 + sx1) // 2 - 42, (sy0 + sy1) // 2 - 42))

        tw1 = draw.textlength(cname, font=f_name)
        tw2 = draw.textlength(cdesc, font=f_desc)
        draw.text(((x0 + x1) / 2 - tw1 / 2, y0 + 132), cname, font=f_name, fill=(*white, 255))
        draw.text(((x0 + x1) / 2 - tw2 / 2, y0 + 153), cdesc, font=f_desc, fill=(*mist, 215))

    # Bottom 8-frame rotating neon ring wait spinner showcase
    draw.text((48, 532), "WAIT SPINNER  //  8-FRAME ROTATING NEON RING (CYAN • MAGENTA • ACID GREEN • SODIUM YELLOW  |  85ms)", font=f_sec, fill=(*cyan, 255))

    box_x0, box_y0, box_x1, box_y1 = 48, 562, W - 48, 760
    draw.rectangle([box_x0, box_y0, box_x1, box_y1], fill=(*surf, 250), outline=(*cyan, 175), width=1)
    draw.rectangle([box_x0 + 4, box_y0 + 4, box_x1 - 4, box_y1 - 4], outline=(*raised, 220), width=1)

    f_pad_x = 18
    f_gap = 14
    fw = (box_x1 - box_x0 - 2 * f_pad_x - 7 * f_gap) // 8
    cycle_cols = [cyan, magenta, green, yellow]
    for i in range(8):
        fx0 = box_x0 + f_pad_x + i * (fw + f_gap)
        fy0 = box_y0 + 16
        fx1 = fx0 + fw
        fy1 = fy0 + 116
        draw.rectangle([fx0, fy0, fx1, fy1], fill=(*card_bg, 255), outline=(*sel, 240), width=1)

        frame_img = render_svg_to_rgba(svg_map["wait"][i], 84, tmp_dir)
        img.alpha_composite(frame_img, ((fx0 + fx1) // 2 - 42, (fy0 + fy1) // 2 - 42))

        lbl = f"FRAME {i + 1:02d}"
        deg = f"{i * 45}°"
        draw.text(((fx0 + fx1) / 2 - draw.textlength(lbl, font=f_name) / 2, fy1 + 12), lbl, font=f_name, fill=(*white, 255))
        draw.text(((fx0 + fx1) / 2 - draw.textlength(deg, font=f_desc) / 2, fy1 + 33), deg, font=f_desc, fill=(*cycle_cols[i % 4], 255))

    # Footer
    draw.text((48, 778), "PALETTE: WET ASPHALT #0E1015  •  FLUORESCENT WHITE #F0F4FA  •  CYAN #2ED8D8  •  MAGENTA #D948B8  •  ACID GREEN #5CD645  •  SODIUM #F2CF3D", font=f_desc, fill=(*mist, 215))
    colophon = "built by TECHAERIS"
    draw.text((W - 48 - draw.textlength(colophon, font=f_desc), 778), colophon, font=f_desc, fill=(*slate, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out_path, format="WEBP", quality=88, method=6)


def enforce_permissions(base_dir: Path) -> None:
    os.chmod(base_dir, 0o755)
    for root, dirs, files in os.walk(base_dir):
        os.chmod(root, 0o755)
        for d in dirs:
            os.chmod(Path(root) / d, 0o755)
        for f in files:
            p = Path(root) / f
            if not p.is_symlink():
                os.chmod(p, 0o644)


def main() -> int:
    script_dir = Path(__file__).resolve().parent
    base_dir = script_dir / THEME_NAME
    xcur_dir = base_dir / "cursors"
    hcur_dir = base_dir / "hyprcursors"
    xcur_dir.mkdir(parents=True, exist_ok=True)
    hcur_dir.mkdir(parents=True, exist_ok=True)

    (base_dir / "index.theme").write_text(
        f"[Icon Theme]\nName={THEME_NAME}\nComment={THEME_COMMENT}\nInherits=Adwaita\n",
        encoding="utf-8",
    )
    (base_dir / "manifest.hl").write_text(
        f"name = {THEME_NAME}\n"
        f"description = {THEME_COMMENT}\n"
        "version = 1.0\n"
        "cursors_directory = hyprcursors\n",
        encoding="utf-8",
    )

    svg_map = build_svg_map()
    alias_count = 0

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        for name, frames in svg_map.items():
            hx32, hy32 = HOTSPOTS[name]
            hx_norm = hx32 / 32.0
            hy_norm = hy32 / 32.0
            overrides = OVERRIDES.get(name, [])

            xcursor_frames: list[tuple[int, int, int, int, Image.Image]] = []
            for size in SIZES:
                hx = int(round(hx_norm * size))
                hy = int(round(hy_norm * size))
                delay = FRAME_DELAY_MS if len(frames) > 1 else 50
                for frame_svg in frames:
                    img = render_svg_to_rgba(frame_svg, size, tmp_path)
                    xcursor_frames.append((size, hx, hy, delay, img))
            write_xcursor(xcur_dir / name, xcursor_frames)

            for alias in overrides:
                link_path = xcur_dir / alias
                if link_path.exists() or link_path.is_symlink():
                    link_path.unlink()
                os.symlink(name, link_path)
                alias_count += 1

            write_hlc(hcur_dir / f"{name}.hlc", name, frames, hx_norm, hy_norm, overrides)

        preview_out = script_dir.parent / "assets" / "cursor-preview.webp"
        render_cursor_preview_sheet(svg_map, preview_out, tmp_path)
        print(f"Rendered cursor preview sheet -> {preview_out} ({preview_out.stat().st_size // 1024} KB)")

    enforce_permissions(base_dir)
    print(f"Built {len(svg_map)} XCursor binaries (24/32/48px, {alias_count} symlinks) + {len(svg_map)} SVG Hyprcursors in {base_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
