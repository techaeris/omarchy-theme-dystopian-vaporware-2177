<div align="center">

<img src="assets/hero.webp" alt="Dystopian Vaporware 2177 Theme for Omarchy 4.6+ Hero Banner" width="100%" />

# Dystopian Vaporware 2177 for Omarchy

**A wet-asphalt concrete & high-voltage neon cyberpunk theme for Omarchy 4.6+, Arch Linux & Hyprland**

[![Omarchy 4.6+](https://img.shields.io/badge/Omarchy-4.6%2B-2ed8d8?style=for-the-badge&labelColor=0e1015)](https://omarchy.org/)
[![Mode: Dark](https://img.shields.io/badge/Mode-Dark-f0f4fa?style=for-the-badge&labelColor=0e1015)](#color-palette--wet-asphalt--high-voltage-neon)
[![Hyprland](https://img.shields.io/badge/Hyprland-Cyber--Neon-d948b8?style=for-the-badge&labelColor=0e1015)](https://hyprland.org/)
[![Strata](https://img.shields.io/badge/Strata%20%26%20Flea-Quattro%20Sync-5cd645?style=for-the-badge&labelColor=0e1015)](#what-is-themed)
[![License: MIT](https://img.shields.io/badge/License-MIT-f2cf3d?style=for-the-badge&labelColor=0e1015)](LICENSE)
[![More Themes](https://img.shields.io/badge/Techaeris-Omarchy%20Themes-e8486e?style=for-the-badge&labelColor=0e1015)](https://techaeris.com/omarchy-themes-github/)

<br />

### Quick One-Line Install (Omarchy 4.6+)

```bash
omarchy-theme-install https://github.com/techaeris/omarchy-theme-dystopian-vaporware-2177
```

</div>

---

## Overview

**Dystopian Vaporware 2177** (`dystopian-vaporware-2177`) pairs a gritty, rain-soaked concrete and wet-asphalt foundation with high-voltage neon accents for **Omarchy 4.6+**. Anchored on **Wet Asphalt** (`#0e1015`) and **Deep Alley Shadow** (`#090a0e`) surfaces with **Rain Mist** (`#ced4e0`) and **Fluorescent White** (`#f0f4fa`) typography, the palette energizes every window and terminal with **Electric Aqua Tube** (`#2ed8d8` / `#5ef2f2`), **Hot Vapor Magenta** (`#d948b8` / `#f56cd8`), **Acid Matrix Green** (`#5cd645` / `#7ef065`), **Sodium Street Yellow** (`#f2cf3d` / `#ffe066`), **Skyline Searchlight Blue** (`#4d88ff` / `#75a4ff`), and **Rose-Crimson Neon** (`#e8486e` / `#ff6e91`)—all contrast-validated via `omarchy agent look theme` (`problems: none`).

> **Original Artwork:** All **11 wallpapers** bundled in [`backgrounds/`](backgrounds/) are **original artwork created specifically for Dystopian Vaporware 2177** (see [`CREDITS.md`](CREDITS.md)).

Built natively on Omarchy 4.6's `colors.toml` template engine—shipping **zero `.lua` or terminal config overrides**—so both `omarchy-theme-install` and `./install.sh` apply cleanly without dropped files.

### What Is Themed

- **Omarchy 4.6 Native Palette ([`colors.toml`](colors.toml)):** Drives Hyprland `45deg` Cyber-Neon active window borders (`#2ed8d8` → `#d948b8` → `#5cd645`), Weathered Concrete inactive borders (`#232732`), **Foot**, **Ghostty**, **Alacritty**, **Kitty**, **Neovim**, **Helix**, **VS Code**, **Qt**, **Obsidian**, **fcitx5**, and RGB keyboard backlighting directly via Omarchy's template engine.
- **Omarchy 4.6 Shell & Waybar ([`shell.toml`](shell.toml), [`waybar.css`](waybar.css)):** Skins the bar, launcher, Omarchy menu, notifications, OSD, polkit prompts, background picker, and lockscreen with Wet Asphalt, Deep Alley Shadow, Neon Haze Violet selection (`#2e1d36`), and Cyber-Neon border gradients.
- **System Monitors, Browsers & Icons ([`btop.theme`](btop.theme), [`chromium.theme`](chromium.theme), [`icons.theme`](icons.theme)):** Electric Aqua → Hot Vapor Magenta → Acid Green telemetry graphs for `btop`, matching Chromium/Helium browser chrome (`14,16,21`), and `Yaru-blue` icon tinting.
- **GTK 3 & GTK 4 ([`gtk.css`](gtk.css) + [`hooks/60-gtk-css-sync`](hooks/60-gtk-css-sync)):** Cohesive `#0e1015` views, `#090a0e` sidebars & headerbars, `#2e1d36` selection highlights, and Electric Aqua / Hot Vapor Magenta / Acid Green accents across GTK 3 & GTK 4 applications.
- **File Managers (Strata & Flea):** Live **Omarchy Quattro** theme sync for both **Strata** and **Flea**, plus a standalone [`strata.toml`](strata.toml) custom palette for Strata's theme library.
- **11 Original `2880x1800` Industrial Concrete/Neon WebP Wallpapers (0% Distortion, Stripped Metadata):** Strict aspect-ratio containment over a wet-asphalt `#0e1015` backdrop with subtle film grain and faint architectural texture, framed in a dark-slate inner bezel (`#232732`) with electric-cyan & weathered-steel corner registration ticks, clean vertical rails (`DYSTOPIAN VAPORWARE // 2177` + plate number & neon status pips), and pure `#0e1015` outer edges for seamless multi-monitor adaptation via [`scripts/adapt-wallpapers.sh`](scripts/adapt-wallpapers.sh).
- **Custom Cursor Pack ([`cursors/VHS-2177/`](cursors/VHS-2177/)):** Dual multi-size XCursor (`24`, `32`, `48` px, 94 entries & symlinks) + native SVG Hyprcursor (`24` `.hlc` archives) featuring a sharp wet-asphalt geometric pointer (`#0e1015` / `#f0f4fa` / `#2ed8d8`) and an **8-frame rotating neon ring wait spinner** cycling through Cyan, Magenta, Acid Green, and Sodium Yellow.
- **Fastfetch Layout ([`fastfetch/`](fastfetch/)):** Minimalist 2177 geometric skyline/ring ASCII emblem ([`fastfetch/dystopian-2177.txt`](fastfetch/dystopian-2177.txt)) and themed [`fastfetch/config.jsonc`](fastfetch/config.jsonc).
- **2 Lockscreen Explorer QML Presets ([`lock-designs/VaporCenter.qml`](lock-designs/VaporCenter.qml) & [`lock-designs/VaporSide.qml`](lock-designs/VaporSide.qml)):** Centered Fluorescent White chromatic clock in a thin architectural frame (`VaporCenter.qml`) and asymmetric bottom-left industrial HUD with Cyber-Neon status pips (`VaporSide.qml`).
- **Custom ASCII Screensaver ([`screensaver/dystopian-2177.txt`](screensaver/dystopian-2177.txt)):** UTF-8 block-art cyberpunk skyline + retro horizon sun paired with a tracked-out `2 1 7 7` wordmark (`68×20`) engineered for `omarchy-screensaver` / `tte` so it never wraps in a fullscreen terminal.

---

## Desktop Showcase

<div align="center">
  <img src="preview.png" alt="Dystopian Vaporware 2177 Desktop Showcase" width="100%" />
  <br />
  <em>Omarchy 4.6 desktop featuring Plate 01 (<code>01-vapor-horizon-overlook.webp</code>), Cyber-Neon 45° active window border, themed shell bar, Dystopian Vaporware 2177 fastfetch layout, and High-Voltage Neon ANSI palette</em>
</div>

---

## Color Palette — Wet Asphalt & High-Voltage Neon

All foreground and semantic accent colors are contrast-validated on **Wet Asphalt** (`#0e1015`) via `omarchy agent look theme` (`problems: none`). Body typography exceeds WCAG AAA (`12.79:1` / `17.24:1`), and every neon accent delivers crisp high-contrast legibility.

| Role | Name | Hex | Contrast on `#0e1015` |
| :--- | :--- | :---: | :---: |
| Background (`color0`) | Wet Asphalt | `#0e1015` | — |
| Dark / Secondary Surface | Deep Alley Shadow | `#090a0e` | — |
| Raised Surface (`color8`) | Weathered Concrete | `#232732` | — |
| Selection Background | Neon Haze Violet | `#2e1d36` | `10.50:1` (fg on sel) |
| Foreground (`color7`) | Rain Mist | `#ced4e0` | `12.79:1` (AAA) |
| Bright Foreground (`color15`) | Fluorescent White | `#f0f4fa` | `17.24:1` (AAA) |
| Muted / Dark Foreground | Damp Slate | `#687082` | `3.83:1` (AA-Large) |
| Cyan (`color6` / `color14`) | Electric Aqua Tube | `#2ed8d8` / `#5ef2f2` | `10.81:1` / `14.01:1` (AAA) |
| Magenta (`color5` / `color13`) | Hot Vapor Magenta | `#d948b8` / `#f56cd8` | `5.05:1` / `7.27:1` (AA / AAA) |
| Green (`color2` / `color10`) | Acid Matrix Green | `#5cd645` / `#7ef065` | `10.11:1` / `13.17:1` (AAA) |
| Yellow (`color3` / `color11`) | Sodium Street Yellow | `#f2cf3d` / `#ffe066` | `12.48:1` / `14.59:1` (AAA) |
| Blue (`color4` / `color12`) | Skyline Searchlight Blue | `#4d88ff` / `#75a4ff` | `5.69:1` / `7.71:1` (AA / AAA) |
| Red (`color1` / `color9`) | Rose-Crimson Neon | `#e8486e` / `#ff6e91` | `5.06:1` / `7.15:1` (AA / AAA) |
| Hyprland Active Border | Cyber-Neon Gradient (`45deg`) | `#2ed8d8` → `#d948b8` → `#5cd645` | — |

---

## Wallpaper Collection (`2880x1800` Original Artwork WebP • 11 Plates)

All **11 original wallpapers** in [`backgrounds/`](backgrounds/) were created specifically for **Dystopian Vaporware 2177** and rendered at native `2880x1800` (16:10) as crisp WebP (`-quality 82`, stripped metadata) with strict aspect-ratio containment (zero cropping or stretching) over a wet-asphalt `#0e1015` background with subtle film grain, dark-slate `#232732` inner bezel, electric-cyan/steel corner registration ticks, neon status pips, and pure `#0e1015` outer edges for seamless multi-monitor adaptation.

<div align="center">

#### Hero Plate 01 — *Vapor Horizon Overlook*

[![Plate 01 Vapor Horizon Overlook](assets/preview-01-vapor-horizon-overlook.webp)](backgrounds/01-vapor-horizon-overlook.webp)

</div>

| `PLATE 02 // Megacity 2177 Skyline` | `PLATE 03 // Reactor Transit Sunset` | `PLATE 04 // Neon Expressway Interchange` |
| :---: | :---: | :---: |
| [![Plate 02](assets/preview-02-megacity-2177-skyline.webp)](backgrounds/02-megacity-2177-skyline.webp) | [![Plate 03](assets/preview-03-reactor-transit-sunset.webp)](backgrounds/03-reactor-transit-sunset.webp) | [![Plate 04](assets/preview-04-neon-expressway-interchange.webp)](backgrounds/04-neon-expressway-interchange.webp) |

| `PLATE 05 // Wet Asphalt Crosswalk` | `PLATE 06 // Elevated Rail in Rain` | `PLATE 07 // Neon Arcade Concourse` |
| :---: | :---: | :---: |
| [![Plate 05](assets/preview-05-wet-asphalt-crosswalk.webp)](backgrounds/05-wet-asphalt-crosswalk.webp) | [![Plate 06](assets/preview-06-elevated-rail-rain.webp)](backgrounds/06-elevated-rail-rain.webp) | [![Plate 07](assets/preview-07-neon-arcade-concourse.webp)](backgrounds/07-neon-arcade-concourse.webp) |

| `PLATE 08 // Concrete Courtyard Tubes` | `PLATE 09 // Harbor Sector Docks` | `PLATE 10 // Skybridge Rain Canyon` |
| :---: | :---: | :---: |
| [![Plate 08](assets/preview-08-concrete-courtyard-tubes.webp)](backgrounds/08-concrete-courtyard-tubes.webp) | [![Plate 09](assets/preview-09-harbor-sector-docks.webp)](backgrounds/09-harbor-sector-docks.webp) | [![Plate 10](assets/preview-10-skybridge-rain-canyon.webp)](backgrounds/10-skybridge-rain-canyon.webp) |

<div align="center">

| `PLATE 11 // CRT Alley Signal` |
| :---: |
| [![Plate 11](assets/preview-11-crt-alley-signal.webp)](backgrounds/11-crt-alley-signal.webp) |

</div>

See [`CREDITS.md`](CREDITS.md) for the complete original artwork plate index.

---

## Custom Cursor Pack — `VHS-2177`

<div align="center">
  <img src="assets/cursor-preview.webp" alt="VHS-2177 Custom Cursor Pack Preview" width="100%" />
</div>

The bundled **`VHS-2177`** cursor pack ships both **multi-size XCursor** (`24`, `32`, `48` px, 94 entries & symlinks including `default`, `left_ptr`, `pointer`, `text`, `wait`, `progress`) and **native SVG Hyprcursor** (`.hlc`) archives with `index.theme` and `manifest.hl` metadata:
- **Pointer (`default` / `left_ptr`):** Sharp wet-asphalt geometric pointer (`#0e1015` fill, `#f0f4fa` Fluorescent White outer edge, `#2ed8d8` Electric Aqua core circuit accent).
- **Animated Wait Spinner (`wait` / `progress`):** 8-frame rotating high-voltage neon ring cycling through Electric Aqua (`#2ed8d8`), Hot Vapor Magenta (`#d948b8`), Acid Matrix Green (`#5cd645`), and Sodium Street Yellow (`#f2cf3d`).

```bash
mkdir -p ~/.local/share/icons ~/.icons
cp -a cursors/VHS-2177 ~/.local/share/icons/VHS-2177
cp -a cursors/VHS-2177 ~/.icons/VHS-2177
hyprctl setcursor VHS-2177 24
```

---

## Lockscreen Explorer QML Presets

Two custom QML lockscreen presets are included in [`lock-designs/`](lock-designs/) for **Omarchy Lockscreen Explorer**:

| `VaporCenter.qml` — Centered Chromatic Architecture | `VaporSide.qml` — Asymmetric Industrial HUD |
| :---: | :---: |
| ![VaporCenter Lockscreen Preview](assets/lockscreen-vapor-center.webp) | ![VaporSide Lockscreen Preview](assets/lockscreen-vapor-side.webp) |
| Centered Fluorescent White (`#f0f4fa`) clock with subtle Electric Aqua (`#2ed8d8`) / Hot Vapor Magenta (`#d948b8`) chromatic offset and thin architectural frame on Wet Asphalt (`#0e1015`). | Asymmetric bottom-left industrial HUD with Cyber-Neon spine (`#2ed8d8` → `#d948b8` → `#5cd645`), neon status pips, telemetry spec strip, and left-aligned passcode field. |

```bash
mkdir -p ~/.config/omarchy/lock-designs
cp lock-designs/VaporCenter.qml lock-designs/VaporSide.qml ~/.config/omarchy/lock-designs/
omarchy-shell lock rescanDesigns
```

---

## Custom ASCII Screensaver

<div align="center">
  <img src="assets/screensaver-preview.webp" alt="Dystopian Vaporware 2177 Custom ASCII Screensaver Preview" width="88%" />
</div>

[`screensaver/dystopian-2177.txt`](screensaver/dystopian-2177.txt) features a UTF-8 block-art **cyberpunk skyline + retro horizon sun** paired with a tracked-out `2 1 7 7` wordmark (`68×20`) sized cleanly for `omarchy-screensaver` / `tte` so it never wraps in a fullscreen terminal.

```bash
cp ~/.config/omarchy/branding/screensaver.txt ~/.config/omarchy/branding/screensaver.txt.bak.$(date +%Y%m%d-%H%M%S)
cp screensaver/dystopian-2177.txt ~/.config/omarchy/branding/screensaver.txt
```

---

## Fastfetch Layout

[`fastfetch/dystopian-2177.txt`](fastfetch/dystopian-2177.txt) and [`fastfetch/config.jsonc`](fastfetch/config.jsonc) pair a minimalist **2177 geometric skyline/ring** emblem with true-color high-voltage neon system telemetry.

```bash
mkdir -p ~/.config/fastfetch
cp fastfetch/config.jsonc fastfetch/dystopian-2177.txt ~/.config/fastfetch/
fastfetch
```

---

## Discord / Vencord Theme

A self-contained [`vencord.theme.css`](vencord.theme.css) theme file (compatible with **Vencord**, **Vesktop**, and **BetterDiscord**, with zero external `@import` dependencies) is included at the repository root to match **Dystopian Vaporware 2177**'s wet-asphalt surfaces and high-voltage neon accents.

1. Copy [`vencord.theme.css`](vencord.theme.css) into your Discord client's `themes/` directory (for example `~/.config/vesktop/themes/`, `~/.config/Vencord/themes/`, or `~/.config/BetterDiscord/themes/`):
   ```bash
   # Example for Vesktop (adjust path for Vencord or BetterDiscord)
   mkdir -p ~/.config/vesktop/themes
   cp vencord.theme.css ~/.config/vesktop/themes/dystopian-vaporware-2177.theme.css
   ```
2. Open Discord/Vesktop → **Settings → Themes** (or **Vencord → Themes**) and toggle **Dystopian Vaporware 2177** on.

---

## Installation

### Option 1: Omarchy CLI (Recommended)

```bash
omarchy-theme-install https://github.com/techaeris/omarchy-theme-dystopian-vaporware-2177
```

### Option 2: Manual / Full Local Install (Includes Multi-Monitor Adapter, GTK Hook & Strata Palette)

```bash
git clone https://github.com/techaeris/omarchy-theme-dystopian-vaporware-2177.git
cd omarchy-theme-dystopian-vaporware-2177
./install.sh
omarchy-theme-set dystopian-vaporware-2177
```

### Using Tern?

This theme works automatically with **[Omarchy for Tern](https://github.com/acrogenesis/tern-omarchy)** by [@acrogenesis](https://github.com/acrogenesis). Install the plugin once inside Tern and it will sync your tabs, sidebar, cursor, selection, and all 16 ANSI colors live whenever you switch Omarchy themes:

```bash
tern plugin install github.com/acrogenesis/tern-omarchy
```

---

## License & Original Artwork

- **License:** [MIT License](LICENSE) covers all theme configurations, color palettes, scripts, cursor builders and cursor packs, Lockscreen Explorer QML presets, fastfetch art, custom ASCII screensaver, and original industrial concrete/neon framing overlays.
- **Original Artwork:** All 11 wallpapers featured in [`backgrounds/`](backgrounds/) are original artwork created specifically for **Dystopian Vaporware 2177** (see [`CREDITS.md`](CREDITS.md)).

---

<div align="center">

Explore more custom Omarchy themes at **[techaeris.com/omarchy-themes-github](https://techaeris.com/omarchy-themes-github/)**

</div>
