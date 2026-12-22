#!/usr/bin/env python3
"""Rebuild Xiaoguga's Retina-HD chatColumn state SVGs, Home wallpapers, and logo.

Features:
- ViewBox-less 1:1 CSS-pixel root SVG with bottom-right percentage anchor
  (`<svg x="100%" y="100%">`) so Xiaoguga stays pinned above the composer's
  outer right corner across all window aspect ratios and DPI scales.
- Positioned slightly further right (`RIGHT_OFFSET = 12`, `PENGUIN_SIZE = 98`)
  to keep clear of the `Review` button and right-aligned message text.
- Multi-breakpoint CSS `@media` auto-scaling so narrow split panes and short
  windows smoothly shrink Xiaoguga around her feet without losing alignment.
- 10 individual pose SVGs (including `sleep` and `think`), 3 time-of-day idle
  loops (`idle-morning`, `idle`, `idle-night`), and Light/Dark Home wallpapers.

Run:
    python scripts/build-assets.py
"""

from __future__ import annotations

import base64
import io
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "src"
ASSETS_DIR = ROOT / "assets"

# --- Responsive chatColumn layout (exact CSS px, anchored to chatColumn bottom-right) ---
PENGUIN_SIZE = 98     # Crisp compact size in CSS px (reduces overlap with Review button / text)
RIGHT_OFFSET = 12     # CSS px from chatColumn right edge (straddles composer's outer right corner)
BOTTOM_OFFSET = 110   # CSS px from chatColumn bottom edge to penguin feet (clears focus ring)
SINGLE_RES = 360      # Pixel resolution embedded in single-pose state SVGs (Retina 3x+)
IDLE_RES = 256        # Pixel resolution embedded in multi-pose idle loop SVGs (Retina 2x+)
IDLE_CYCLE_SEC = 28   # Total duration of daytime idle animation loops
NIGHT_CYCLE_SEC = 30  # Calm slower duration for late-night idle loop

HALF = PENGUIN_SIZE // 2
ANCHOR_X = -(RIGHT_OFFSET + HALF)
ANCHOR_Y = -BOTTOM_OFFSET


def clean_png_bytes(img_path: Path, size: int) -> bytes:
    """Resize PNG to a uniform square canvas (feet bottom-aligned) with zero metadata chunks."""
    src = Image.open(img_path).convert("RGBA")
    bbox = src.getbbox()
    if bbox:
        src = src.crop(bbox)
    pad = int(size * 0.94)
    scale = min(pad / src.width, pad / src.height)
    resized = src.resize(
        (int(round(src.width * scale)), int(round(src.height * scale))),
        Image.Resampling.LANCZOS,
    )
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.alpha_composite(resized, ((size - resized.width) // 2, size - 1 - resized.height))

    pure = Image.frombytes("RGBA", canvas.size, canvas.tobytes())
    buf = io.BytesIO()
    pure.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def build_logo() -> None:
    src = Image.open(SRC_DIR / "wave.png").convert("RGBA")
    bbox = src.getbbox()
    if bbox:
        src = src.crop(bbox)
    size = 180
    scale = min(148 / src.width, 148 / src.height)
    resized = src.resize(
        (int(round(src.width * scale)), int(round(src.height * scale))),
        Image.Resampling.LANCZOS,
    )
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.alpha_composite(resized, ((size - resized.width) // 2, (size - resized.height) // 2))
    pure = Image.frombytes("RGBA", canvas.size, canvas.tobytes())
    pure.save(ASSETS_DIR / "logo.png", format="PNG", optimize=True)


def common_defs() -> str:
    return """    <radialGradient id="xgHalo" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#FFF5DE" stop-opacity="0.15"/>
      <stop offset="52%" stop-color="#FFF5DE" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#FFF5DE" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="xgShadow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#1E1712" stop-opacity="0.22"/>
      <stop offset="65%" stop-color="#1E1712" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#1E1712" stop-opacity="0"/>
    </radialGradient>"""


def backdrop_elements(shadow_cls: str = "") -> str:
    cls = f"xg-shadow {shadow_cls}".strip()
    halo_y = -int(PENGUIN_SIZE * 0.44)
    halo_rx = int(PENGUIN_SIZE * 0.58)
    halo_ry = int(PENGUIN_SIZE * 0.52)
    sh_rx = int(PENGUIN_SIZE * 0.31)
    return (
        f'        <ellipse class="xg-halo" cx="0" cy="{halo_y}" rx="{halo_rx}" ry="{halo_ry}" fill="url(#xgHalo)"/>\n'
        f'        <ellipse class="{cls}" cx="0" cy="0" rx="{sh_rx}" ry="5" fill="url(#xgShadow)"/>'
    )


def common_motions_css() -> str:
    return """
      .resp, .enter, .xg-shadow, .act,
      .sparkle-a, .sparkle-b, .ex-star-a, .ex-star-b,
      .note-a, .read-a, .read-b, .dust-a, .speed-a, .speed-b, .sweat-a,
      .steam-a, .steam-b, .heart-a, .heart-b, .heart-c,
      .zzz-a, .zzz-b, .think-d1, .think-d2, .think-d3, .think-q {
        transform-origin: 0px 0px;
      }

      /* Multi-breakpoint responsive sizing anchored at feet (0, 0) */
      @media (max-width: 560px), (max-height: 460px) {
        .resp { transform: scale(0.84); }
      }
      @media (max-width: 420px), (max-height: 340px) {
        .resp { transform: scale(0.72); }
      }

      .enter {
        animation: poseEnter 0.34s cubic-bezier(0.22, 1, 0.36, 1) 1 both;
      }
      @keyframes poseEnter {
        0% { opacity: 0.72; transform: translateY(7px) scale(0.92); }
        62% { opacity: 1; transform: translateY(-2.5px) scale(1.028); }
        100% { opacity: 1; transform: translateY(0px) scale(1); }
      }

      @keyframes shadowBounce {
        0%, 100% { transform: scaleX(1); opacity: 1; }
        50% { transform: scaleX(0.84); opacity: 0.65; }
      }
      @keyframes shadowJump {
        0%, 44%, 86%, 100% { transform: scaleX(1); opacity: 1; }
        22%, 66% { transform: scaleX(0.76); opacity: 0.55; }
      }
      @keyframes shadowHeart {
        0%, 100% { transform: scaleX(1); opacity: 1; }
        35% { transform: scaleX(0.84); opacity: 0.68; }
        65% { transform: scaleX(1.02); opacity: 1; }
        82% { transform: scaleX(0.92); opacity: 0.84; }
      }
      .sh-run { animation: shadowBounce 0.6s ease-in-out infinite; }
      .sh-excited { animation: shadowJump 1.15s ease-in-out infinite; }
      .sh-heart { animation: shadowHeart 1.7s ease-in-out infinite; }

      @keyframes actWave {
        0%, 100% { transform: translateY(0px) rotate(0deg); }
        25% { transform: translateY(-4px) rotate(-3deg); }
        50% { transform: translateY(0px) rotate(1.5deg); }
        75% { transform: translateY(-3px) rotate(3deg); }
      }
      .act-wave { animation: actWave 1.8s ease-in-out infinite; }

      @keyframes actCode {
        0%, 100% { transform: translateY(0px) scaleY(1); }
        25% { transform: translateY(0px) scaleY(0.975) rotate(-0.9deg); }
        50% { transform: translateY(-1px) scaleY(1.01) rotate(0.9deg); }
        75% { transform: translateY(0px) scaleY(0.978) rotate(-0.7deg); }
      }
      .act-code { animation: actCode 0.68s ease-in-out infinite; }

      @keyframes actRead {
        0%, 100% { transform: translateY(0px) scaleY(1) rotate(0deg); }
        50% { transform: translateY(-2px) scaleY(1.016) rotate(1.3deg); }
      }
      .act-read { animation: actRead 2.5s ease-in-out infinite; }

      @keyframes actTea {
        0%, 100% { transform: translateY(0px) rotate(0deg); }
        50% { transform: translateY(-1.5px) rotate(-1.8deg); }
      }
      .act-tea { animation: actTea 2.8s ease-in-out infinite; }

      @keyframes actHeart {
        0%, 100% { transform: translateY(0px) scale(1); }
        35% { transform: translateY(-6px) scale(1.028); }
        65% { transform: translateY(0px) scale(0.99); }
        82% { transform: translateY(-2.5px) scale(1.012); }
      }
      .act-heart { animation: actHeart 1.7s ease-in-out infinite; }

      @keyframes actExcited {
        0%, 100% { transform: translateY(0px) rotate(0deg); }
        22% { transform: translateY(-8px) rotate(-3.6deg); }
        44% { transform: translateY(0px) rotate(0deg); }
        66% { transform: translateY(-8px) rotate(3.6deg); }
        86% { transform: translateY(0px) rotate(0deg); }
      }
      .act-excited { animation: actExcited 1.15s ease-in-out infinite; }

      @keyframes actRun {
        0%, 100% { transform: translateX(-4px) translateY(0px) rotate(2.8deg); }
        50% { transform: translateX(4px) translateY(-5.5px) rotate(-2deg); }
      }
      .act-run { animation: actRun 0.6s ease-in-out infinite; }

      @keyframes actBow {
        0%, 100% { transform: translateY(0px) rotate(0deg); }
        42%, 58% { transform: translateY(0px) rotate(-4.5deg); }
      }
      .act-bow { animation: actBow 2.2s ease-in-out infinite; }

      @keyframes actSleep {
        0%, 100% { transform: translateY(0px) scaleY(1) rotate(-0.8deg); }
        50% { transform: translateY(0px) scaleY(1.026) rotate(1.4deg); }
      }
      .act-sleep { animation: actSleep 3.8s ease-in-out infinite; }

      @keyframes actThink {
        0%, 100% { transform: translateY(0px) rotate(0deg); }
        38% { transform: translateY(-2px) rotate(2.4deg); }
        72% { transform: translateY(-1px) rotate(-1.4deg); }
      }
      .act-think { animation: actThink 2.7s ease-in-out infinite; }

      @keyframes floatUp {
        0% { transform: translateY(5px); opacity: 0; }
        28% { opacity: 0.9; }
        100% { transform: translateY(-16px); opacity: 0; }
      }
      @keyframes floatSlow {
        0% { transform: translateY(4px) scale(0.82); opacity: 0; }
        35% { opacity: 0.85; }
        100% { transform: translateY(-13px) scale(1.06); opacity: 0; }
      }
      @keyframes noteDrift {
        0% { transform: translate(0px, 5px) rotate(-8deg) scale(0.86); opacity: 0; }
        30% { opacity: 0.92; }
        100% { transform: translate(-7px, -15px) rotate(10deg) scale(1.04); opacity: 0; }
      }
      @keyframes dustPuff {
        0% { transform: translate(4px, 0px) scale(0.55); opacity: 0; }
        28% { opacity: 0.78; }
        100% { transform: translate(-14px, -5px) scale(1.2); opacity: 0; }
      }
      @keyframes speedLine {
        0% { transform: translateX(6px); opacity: 0; }
        30% { opacity: 0.82; }
        100% { transform: translateX(-14px); opacity: 0; }
      }
      @keyframes sweatDrop {
        0% { transform: translateY(-3px) scale(0.88); opacity: 0; }
        25% { opacity: 0.9; }
        75% { opacity: 0.85; }
        100% { transform: translateY(8px) scale(1); opacity: 0; }
      }
      @keyframes zzzDrift {
        0% { transform: translate(0px, 4px) scale(0.74) rotate(-8deg); opacity: 0; }
        25% { opacity: 0.92; }
        78% { opacity: 0.78; }
        100% { transform: translate(-9px, -19px) scale(1.12) rotate(8deg); opacity: 0; }
      }
      @keyframes dotPulse {
        0%, 100% { opacity: 0.25; transform: scale(0.75); }
        45% { opacity: 0.95; transform: scale(1.15); }
      }
      @keyframes thinkBob {
        0%, 100% { transform: translateY(0px) rotate(-4deg); opacity: 0.78; }
        50% { transform: translateY(-4px) rotate(5deg); opacity: 1; }
      }

      .steam-a { animation: floatUp 2.2s ease-out infinite; }
      .steam-b { animation: floatUp 2.2s ease-out 1.1s infinite; }
      .heart-a { animation: floatUp 1.85s ease-out infinite; }
      .heart-b { animation: floatUp 1.85s ease-out 0.62s infinite; }
      .heart-c { animation: floatUp 1.85s ease-out 1.24s infinite; }
      .note-a { animation: noteDrift 2.1s ease-out infinite; }
      .read-a { animation: floatSlow 2.6s ease-out infinite; }
      .read-b { animation: floatSlow 2.6s ease-out 1.3s infinite; }
      .dust-a { animation: dustPuff 0.6s ease-out infinite; }
      .speed-a { animation: speedLine 0.6s ease-out infinite; }
      .speed-b { animation: speedLine 0.6s ease-out 0.3s infinite; }
      .sweat-a { animation: sweatDrop 2.1s ease-in-out infinite; }
      .zzz-a { animation: zzzDrift 3.0s ease-out infinite; }
      .zzz-b { animation: zzzDrift 3.0s ease-out 1.5s infinite; }
      .think-d1 { animation: dotPulse 1.5s ease-in-out 0s infinite; }
      .think-d2 { animation: dotPulse 1.5s ease-in-out 0.25s infinite; }
      .think-d3 { animation: dotPulse 1.5s ease-in-out 0.5s infinite; }
      .think-q { animation: thinkBob 2.2s ease-in-out infinite; }

      @keyframes sparkleBlink {
        0%, 100% { opacity: 0.22; transform: scale(0.78); }
        50% { opacity: 0.98; transform: scale(1.14); }
      }
      .sparkle-a { animation: sparkleBlink 1.05s ease-in-out infinite; }
      .sparkle-b { animation: sparkleBlink 1.05s ease-in-out 0.52s infinite; }
      .ex-star-a { animation: sparkleBlink 0.95s ease-in-out infinite; }
      .ex-star-b { animation: sparkleBlink 0.95s ease-in-out 0.48s infinite; }
"""


def star_path_local(r: int, ir: int) -> str:
    return (
        f"M0 {-r} L{ir} {-ir} L{r} 0 "
        f"L{ir} {ir} L0 {r} L{-ir} {ir} "
        f"L{-r} 0 L{-ir} {-ir} Z"
    )


def pose_extras(name: str) -> str:
    """Extras in local coordinates where (0, 0) = penguin feet center-bottom.

    Penguin image occupies x=[-HALF, HALF], y=[-PENGUIN_SIZE, 0].
    All right-edge coordinates stay <= HALF + 4 so nothing clips at RIGHT_OFFSET=12.
    """
    top = -PENGUIN_SIZE

    if name == "wave":
        nx = -HALF + 12
        ny = top + 16
        return (
            f'\n          <g transform="translate({nx}, {ny})">'
            f'<g class="note-a" fill="#F2B83B">'
            f'<ellipse cx="-2" cy="4.5" rx="3.8" ry="2.8" transform="rotate(-20 -2 4.5)"/>'
            f'<path d="M1.0 4 L1.0 -7 L7.8 -8.8 L7.8 -5.4 L3.0 -4.2 L3.0 4 Z"/>'
            f'</g></g>'
        )
    if name == "code":
        sx = -HALF + int(PENGUIN_SIZE * 0.86)
        sy = top + int(PENGUIN_SIZE * 0.36)
        return (
            f'\n          <g transform="translate({sx}, {sy})">'
            f'<path class="sparkle-a" d="{star_path_local(7, 2)}" fill="#F0B93A"/></g>'
            f'\n          <g transform="translate({sx+9}, {sy-12})">'
            f'<path class="sparkle-b" d="{star_path_local(4, 1)}" fill="#F7D36E"/></g>'
        )
    if name == "read":
        rx1 = -HALF + int(PENGUIN_SIZE * 0.85)
        ry1 = top + int(PENGUIN_SIZE * 0.31)
        return (
            f'\n          <g transform="translate({rx1}, {ry1})">'
            f'<path class="read-a" d="{star_path_local(5, 2)}" fill="#F2BE46"/></g>'
            f'\n          <g transform="translate({rx1+9}, {ry1+10})">'
            f'<circle class="read-b" cx="0" cy="0" r="2.4" fill="#F6D478"/></g>'
        )
    if name == "run":
        dx = -HALF + 5
        dy = -7
        lx = -HALF - 2
        ly = top + 44
        return (
            f'\n          <g transform="translate({dx}, {dy})">'
            f'<g class="dust-a" fill="#D9CFC3" opacity="0.85">'
            f'<circle cx="0" cy="0" r="4"/>'
            f'<circle cx="-4.5" cy="1.8" r="2.8"/>'
            f'<circle cx="3.5" cy="1.8" r="2.4"/>'
            f'</g></g>'
            f'\n          <g transform="translate({lx}, {ly})">'
            f'<line class="speed-a" x1="-9" y1="0" x2="4" y2="0" stroke="#E9B84E" stroke-width="2" stroke-linecap="round"/></g>'
            f'\n          <g transform="translate({lx}, {ly+12})">'
            f'<line class="speed-b" x1="-13" y1="0" x2="2" y2="0" stroke="#E9B84E" stroke-width="1.6" stroke-linecap="round"/></g>'
        )
    if name == "tea":
        tx = -HALF + int(PENGUIN_SIZE * 0.315)
        ty = top + int(PENGUIN_SIZE * 0.555)
        return (
            f'\n          <g transform="translate({tx}, {ty})">'
            f'<g class="steam-a" fill="none" stroke="#D5BC9B" stroke-width="1.8" stroke-linecap="round">'
            f'<path d="M0 0 Q-2.6 -5.5 0 -11 Q2.6 -16.5 0 -21"/></g></g>'
            f'\n          <g transform="translate({tx+6}, {ty+2})">'
            f'<g class="steam-b" fill="none" stroke="#D5BC9B" stroke-width="1.6" stroke-linecap="round">'
            f'<path d="M0 0 Q2.6 -5.5 0 -11 Q-2.6 -16.5 0 -21"/></g></g>'
        )
    if name == "heart":
        hy = top - 1
        return (
            f'\n          <g transform="translate(0, {hy})">'
            f'<path class="heart-a" d="M0 0 C0 -3.6, -5.4 -5.4, -5.4 -0.9 C-5.4 2.7, 0 5.4, 0 7.2 C0 5.4, 5.4 2.7, 5.4 -0.9 C5.4 -5.4, 0 -3.6, 0 0 Z" fill="#EC6F68"/></g>'
            f'\n          <g transform="translate(16, {hy+7})">'
            f'<path class="heart-b" d="M0 0 C0 -2.7, -4 -4, -4 -0.7 C-4 2, 0 4, 0 5.4 C0 4, 4 2, 4 -0.7 C4 -4, 0 -2.7, 0 0 Z" fill="#F49A93"/></g>'
            f'\n          <g transform="translate(-16, {hy+9})">'
            f'<path class="heart-c" d="M0 0 C0 -2.2, -3.2 -3.3, -3.2 -0.7 C-3.2 1.5, 0 3.2, 0 4.3 C0 3.2, 3.2 1.5, 3.2 -0.7 C3.2 -3.3, 0 -2.2, 0 0 Z" fill="#F6B2AC"/></g>'
        )
    if name == "excited":
        ex1_x = -HALF + 4
        ex1_y = top + 12
        ex2_x = HALF - 3
        ex2_y = top + 15
        return (
            f'\n          <g transform="translate({ex1_x}, {ex1_y})">'
            f'<path class="ex-star-a" d="{star_path_local(6, 2)}" fill="#F5C443"/></g>'
            f'\n          <g transform="translate({ex2_x}, {ex2_y})">'
            f'<path class="ex-star-b" d="{star_path_local(5, 2)}" fill="#F7D56B"/></g>'
            f'\n          <g transform="translate(-2, {top-2})">'
            f'<g class="note-a" fill="#F08B7D">'
            f'<ellipse cx="-2" cy="3.5" rx="3.4" ry="2.5" transform="rotate(-20 -2 3.5)"/>'
            f'<path d="M0.8 3 L0.8 -6.8 L6.8 -8.4 L6.8 -5.2 L2.6 -4 L2.6 3 Z"/>'
            f'</g></g>'
        )
    if name == "bow":
        bx = -HALF + 10
        by = top + 24
        return (
            f'\n          <g transform="translate({bx}, {by})">'
            f'<g class="sweat-a">'
            f'<path d="M0 -6.5 C4.4 -1, 4.8 4, 0 6 C-4.8 4, -4.4 -1, 0 -6.5 Z" fill="#89C9E8" stroke="#5EA9CE" stroke-width="0.85"/>'
            f'<circle cx="-1.3" cy="1" r="1.1" fill="#FFFFFF" opacity="0.88"/>'
            f'</g></g>'
        )
    if name == "sleep":
        zx1 = -HALF + 12
        zy1 = top + 10
        zx2 = -HALF + 24
        zy2 = top + 2
        return (
            f'\n          <g transform="translate({zx1}, {zy1})">'
            f'<path class="zzz-a" d="M-4 -4.5 L4 -4.5 L-4 4.5 L4 4.5" fill="none" stroke="#A794D4" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></g>'
            f'\n          <g transform="translate({zx2}, {zy2})">'
            f'<path class="zzz-b" d="M-3 -3.2 L3 -3.2 L-3 3.2 L3 3.2" fill="none" stroke="#C6B5E8" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></g>'
        )
    if name == "think":
        tx = -HALF + 8
        ty = top + 12
        return (
            f'\n          <g transform="translate({tx}, {ty+10})">'
            f'<circle class="think-d1" cx="0" cy="0" r="2.2" fill="#E8B44B"/></g>'
            f'\n          <g transform="translate({tx-6}, {ty+4})">'
            f'<circle class="think-d2" cx="0" cy="0" r="2.6" fill="#EEBF5E"/></g>'
            f'\n          <g transform="translate({tx-11}, {ty-4})">'
            f'<circle class="think-d3" cx="0" cy="0" r="3.0" fill="#F4CE79"/></g>'
            f'\n          <g transform="translate({tx-10}, {ty-16})">'
            f'<g class="think-q">'
            f'<path d="M-3.2 -3.5 C-3.2 -6.5, 3.2 -6.5, 3.2 -3.2 C3.2 -1.0, 0.2 -0.6, 0.2 1.8" fill="none" stroke="#E5A93B" stroke-width="2.2" stroke-linecap="round"/>'
            f'<circle cx="0.2" cy="5.2" r="1.35" fill="#E5A93B"/>'
            f'</g></g>'
        )
    return ""


REDUCED_MOTION_SELECTORS = (
    ".enter, .xg-shadow, .act, .steam-a, .steam-b, .heart-a, .heart-b, .heart-c, "
    ".sparkle-a, .sparkle-b, .ex-star-a, .ex-star-b, .note-a, .read-a, .read-b, "
    ".dust-a, .speed-a, .speed-b, .sweat-a, .zzz-a, .zzz-b, "
    ".think-d1, .think-d2, .think-d3, .think-q"
)


def write_and_verify_svg(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")
    ET.fromstring(content)
    size = path.stat().st_size
    if size > 512 * 1024:
        raise RuntimeError(f"{path.name} exceeded 512 KiB SVG limit ({size} bytes)")
    print(f"  built {path.name:24s} ({size / 1024:5.1f} KiB)")


def build_idle_svg(
    filename: str,
    idle_seq: list[tuple[str, str, float, float]],
    cycle_sec: int,
    reduced_index: int,
    defs_gradients: str,
    motions: str,
) -> None:
    hf = 1.2
    slot_css = []
    idle_layers = []
    for i, (pname, act_cls, st, en) in enumerate(idle_seq):
        if i == 0:
            kf = (
                f"@keyframes islot0 {{\n"
                f"        0% {{ opacity: 1; }}\n"
                f"        {en - hf:.2f}% {{ opacity: 1; }}\n"
                f"        {en + hf:.2f}% {{ opacity: 0; }}\n"
                f"        {100.0 - hf:.2f}% {{ opacity: 0; }}\n"
                f"        100% {{ opacity: 1; }}\n"
                f"      }}"
            )
        elif i == len(idle_seq) - 1:
            kf = (
                f"@keyframes islot{i} {{\n"
                f"        0% {{ opacity: 0; }}\n"
                f"        {st - hf:.2f}% {{ opacity: 0; }}\n"
                f"        {st + hf:.2f}% {{ opacity: 1; }}\n"
                f"        {100.0 - hf:.2f}% {{ opacity: 1; }}\n"
                f"        100% {{ opacity: 0; }}\n"
                f"      }}"
            )
        else:
            kf = (
                f"@keyframes islot{i} {{\n"
                f"        0% {{ opacity: 0; }}\n"
                f"        {st - hf:.2f}% {{ opacity: 0; }}\n"
                f"        {st + hf:.2f}% {{ opacity: 1; }}\n"
                f"        {en - hf:.2f}% {{ opacity: 1; }}\n"
                f"        {en + hf:.2f}% {{ opacity: 0; }}\n"
                f"        100% {{ opacity: 0; }}\n"
                f"      }}"
            )
        slot_css.append(kf)
        slot_css.append(f".is{i} {{ opacity: 0; animation: islot{i} {cycle_sec}s linear infinite; }}")
        b64 = base64.b64encode(clean_png_bytes(SRC_DIR / f"{pname}.png", IDLE_RES)).decode("ascii")
        extra = pose_extras(pname)
        idle_layers.append(
            f'          <g class="islot is{i}">\n'
            f'            <g class="act {act_cls}">\n'
            f'              <image x="{-HALF}" y="{-PENGUIN_SIZE}" width="{PENGUIN_SIZE}" height="{PENGUIN_SIZE}" href="data:image/png;base64,{b64}"/>{extra}\n'
            f'            </g>\n'
            f'          </g>'
        )

    other_slots = ", ".join(f".is{i}" for i in range(len(idle_seq)) if i != reduced_index)
    slot_css_str = "\n      ".join(slot_css)
    idle_layers_str = "\n".join(idle_layers)
    idle_backdrop = backdrop_elements()
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">
  <defs>
{defs_gradients}
    <style>
{motions}
      {slot_css_str}

      @media (prefers-reduced-motion: reduce) {{
        .islot, {REDUCED_MOTION_SELECTORS} {{ animation: none !important; }}
        .is{reduced_index} {{ opacity: 1 !important; }}
        {other_slots} {{ opacity: 0 !important; }}
      }}
    </style>
  </defs>
  <svg x="100%" y="100%" width="1" height="1" overflow="visible">
    <g transform="translate({ANCHOR_X}, {ANCHOR_Y})">
      <g class="resp">
{idle_backdrop}
        <g class="enter">
{idle_layers_str}
        </g>
      </g>
    </g>
  </svg>
</svg>
"""
    write_and_verify_svg(ASSETS_DIR / filename, svg)


def verify_home_wallpapers() -> None:
    """Verify raster Home/New-Chat wallpapers (home-light.webp / home-dark.webp)."""
    for name in ("home-light.webp", "home-dark.webp"):
        path = ASSETS_DIR / name
        if path.exists():
            size = path.stat().st_size
            if size > 4 * 1024 * 1024:
                raise RuntimeError(f"{name} exceeded 4 MiB raster wallpaper limit ({size} bytes)")
            print(f"  verified {name:21s} ({size / 1024:5.1f} KiB)")
        else:
            print(f"  warning: missing {name}")


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    build_logo()
    print(f"  built {'logo.png':24s} ({(ASSETS_DIR / 'logo.png').stat().st_size / 1024:5.1f} KiB)")

    defs_gradients = common_defs()
    motions = common_motions_css()

    single_states = [
        ("wave", "act-wave", ""),
        ("code", "act-code", ""),
        ("read", "act-read", ""),
        ("run", "act-run", "sh-run"),
        ("heart", "act-heart", "sh-heart"),
        ("bow", "act-bow", ""),
        ("tea", "act-tea", ""),
        ("excited", "act-excited", "sh-excited"),
        ("sleep", "act-sleep", ""),
        ("think", "act-think", ""),
    ]
    for name, act_cls, sh_cls in single_states:
        b64 = base64.b64encode(clean_png_bytes(SRC_DIR / f"{name}.png", SINGLE_RES)).decode("ascii")
        extra = pose_extras(name)
        backdrop = backdrop_elements(sh_cls)
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">
  <defs>
{defs_gradients}
    <style>
{motions}
      @media (prefers-reduced-motion: reduce) {{
        {REDUCED_MOTION_SELECTORS} {{ animation: none !important; }}
      }}
    </style>
  </defs>
  <svg x="100%" y="100%" width="1" height="1" overflow="visible">
    <g transform="translate({ANCHOR_X}, {ANCHOR_Y})">
      <g class="resp">
{backdrop}
        <g class="enter">
          <g class="act {act_cls}">
            <image x="{-HALF}" y="{-PENGUIN_SIZE}" width="{PENGUIN_SIZE}" height="{PENGUIN_SIZE}" href="data:image/png;base64,{b64}"/>{extra}
          </g>
        </g>
      </g>
    </g>
  </svg>
</svg>
"""
        write_and_verify_svg(ASSETS_DIR / f"state-{name}.svg", svg)

    # 3 time-aware idle loops
    build_idle_svg(
        "state-idle-morning.svg",
        [
            ("wave", "act-wave", 0.0, 28.0),
            ("excited", "act-excited", 28.0, 52.0),
            ("tea", "act-tea", 52.0, 78.0),
            ("heart", "act-heart", 78.0, 100.0),
        ],
        IDLE_CYCLE_SEC,
        reduced_index=0,
        defs_gradients=defs_gradients,
        motions=motions,
    )
    build_idle_svg(
        "state-idle.svg",
        [
            ("excited", "act-excited", 0.0, 16.0),
            ("tea", "act-tea", 16.0, 50.0),
            ("wave", "act-wave", 50.0, 76.0),
            ("heart", "act-heart", 76.0, 100.0),
        ],
        IDLE_CYCLE_SEC,
        reduced_index=1,
        defs_gradients=defs_gradients,
        motions=motions,
    )
    build_idle_svg(
        "state-idle-night.svg",
        [
            ("sleep", "act-sleep", 0.0, 44.0),
            ("tea", "act-tea", 44.0, 76.0),
            ("heart", "act-heart", 76.0, 100.0),
        ],
        NIGHT_CYCLE_SEC,
        reduced_index=0,
        defs_gradients=defs_gradients,
        motions=motions,
    )

    verify_home_wallpapers()


if __name__ == "__main__":
    main()
