#!/usr/bin/env python3
"""Rebuild Xiaoguga's Retina-HD state SVGs and logo from transparent PNGs in src/.

Adjust PENGUIN_X / PENGUIN_Y / PENGUIN_SIZE below to fine-tune position or size,
or replace any PNG in src/ with your own character art, then run:

    python3 scripts/build-assets.py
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

# --- Layout configuration (chatColumn SVG viewBox = 760 x 820, anchored bottom-right) ---
VIEWBOX_W = 760
VIEWBOX_H = 820
PENGUIN_X = 618       # Horizontal left offset (smaller moves left, larger moves right)
PENGUIN_Y = 614       # Vertical top offset (larger moves down closer to composer edge)
PENGUIN_SIZE = 112    # Display size in SVG units (~115 CSS px on standard desktop)
SINGLE_RES = 360      # Pixel resolution embedded in single-pose state SVGs (Retina 3x)
IDLE_RES = 256        # Pixel resolution embedded in 4-pose idle loop SVG (Retina 2x+)
IDLE_CYCLE_SEC = 28   # Total duration of the idle animation loop

OX = PENGUIN_X + PENGUIN_SIZE // 2
OY = PENGUIN_Y + PENGUIN_SIZE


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

    # Create a brand-new pixel buffer so no EXIF / tEXt / iTXt metadata survives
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


def common_motions_css() -> str:
    spark_x = PENGUIN_X + int(PENGUIN_SIZE * 0.875)
    spark_y = PENGUIN_Y + int(PENGUIN_SIZE * 0.375)
    return f"""
      .act {{ transform-origin: {OX}px {OY}px; }}

      @keyframes actWave {{
        0%, 100% {{ transform: translateY(0px) rotate(0deg); }}
        25% {{ transform: translateY(-4px) rotate(-3deg); }}
        50% {{ transform: translateY(0px) rotate(1.5deg); }}
        75% {{ transform: translateY(-3px) rotate(3deg); }}
      }}
      .act-wave {{ animation: actWave 1.8s ease-in-out infinite; }}

      @keyframes actCode {{
        0%, 100% {{ transform: translateY(0px) scaleY(1); }}
        25% {{ transform: translateY(0px) scaleY(0.975) rotate(-0.9deg); }}
        50% {{ transform: translateY(-1px) scaleY(1.01) rotate(0.9deg); }}
        75% {{ transform: translateY(0px) scaleY(0.978) rotate(-0.7deg); }}
      }}
      .act-code {{ animation: actCode 0.68s ease-in-out infinite; }}

      @keyframes actRead {{
        0%, 100% {{ transform: translateY(0px) scaleY(1) rotate(0deg); }}
        50% {{ transform: translateY(-2px) scaleY(1.016) rotate(1.3deg); }}
      }}
      .act-read {{ animation: actRead 2.5s ease-in-out infinite; }}

      @keyframes actTea {{
        0%, 100% {{ transform: translateY(0px) rotate(0deg); }}
        50% {{ transform: translateY(-1.5px) rotate(-1.8deg); }}
      }}
      .act-tea {{ animation: actTea 2.8s ease-in-out infinite; }}

      @keyframes actHeart {{
        0%, 100% {{ transform: translateY(0px) scale(1); }}
        35% {{ transform: translateY(-6px) scale(1.028); }}
        65% {{ transform: translateY(0px) scale(0.99); }}
        82% {{ transform: translateY(-2.5px) scale(1.012); }}
      }}
      .act-heart {{ animation: actHeart 1.7s ease-in-out infinite; }}

      @keyframes actExcited {{
        0%, 100% {{ transform: translateY(0px) rotate(0deg); }}
        22% {{ transform: translateY(-9px) rotate(-3.8deg); }}
        44% {{ transform: translateY(0px) rotate(0deg); }}
        66% {{ transform: translateY(-9px) rotate(3.8deg); }}
        86% {{ transform: translateY(0px) rotate(0deg); }}
      }}
      .act-excited {{ animation: actExcited 1.15s ease-in-out infinite; }}

      @keyframes actRun {{
        0%, 100% {{ transform: translateX(-4px) translateY(0px) rotate(2.8deg); }}
        50% {{ transform: translateX(4px) translateY(-6px) rotate(-2deg); }}
      }}
      .act-run {{ animation: actRun 0.6s ease-in-out infinite; }}

      @keyframes actBow {{
        0%, 100% {{ transform: translateY(0px) rotate(0deg); }}
        42%, 58% {{ transform: translateY(0px) rotate(-4.5deg); }}
      }}
      .act-bow {{ animation: actBow 2.2s ease-in-out infinite; }}

      @keyframes floatUp {{
        0% {{ transform: translateY(5px); opacity: 0; }}
        28% {{ opacity: 0.88; }}
        100% {{ transform: translateY(-17px); opacity: 0; }}
      }}
      .steam-a {{ animation: floatUp 2.2s ease-out infinite; }}
      .steam-b {{ animation: floatUp 2.2s ease-out 1.1s infinite; }}
      .heart-a {{ animation: floatUp 1.85s ease-out infinite; }}
      .heart-b {{ animation: floatUp 1.85s ease-out 0.92s infinite; }}

      @keyframes sparkleBlink {{
        0%, 100% {{ opacity: 0.25; transform: scale(0.82); }}
        50% {{ opacity: 0.96; transform: scale(1.12); }}
      }}
      .sparkle-a {{
        transform-origin: {spark_x}px {spark_y}px;
        animation: sparkleBlink 1.05s ease-in-out infinite;
      }}
"""


def pose_extras(name: str) -> str:
    sx = PENGUIN_X + int(PENGUIN_SIZE * 0.875)
    sy = PENGUIN_Y + int(PENGUIN_SIZE * 0.375)
    tx = PENGUIN_X + int(PENGUIN_SIZE * 0.304)
    ty = PENGUIN_Y + int(PENGUIN_SIZE * 0.554)
    hx = OX
    hy = PENGUIN_Y - 1

    if name == "code":
        return (
            f'\n      <path class="sparkle-a" d="M{sx} {sy-8} L{sx+2} {sy-2} L{sx+8} {sy} '
            f'L{sx+2} {sy+2} L{sx} {sy+8} L{sx-2} {sy+2} L{sx-8} {sy} L{sx-2} {sy-2} Z" fill="#F0B93A"/>'
        )
    if name == "tea":
        return (
            f'\n      <g class="steam-a" fill="none" stroke="#E0CCB0" stroke-width="2" stroke-linecap="round">'
            f'<path d="M{tx} {ty} Q{tx-3} {ty-6} {tx} {ty-12} Q{tx+3} {ty-18} {tx} {ty-23}"/></g>'
            f'\n      <g class="steam-b" fill="none" stroke="#E0CCB0" stroke-width="1.8" stroke-linecap="round">'
            f'<path d="M{tx+7} {ty+2} Q{tx+10} {ty-4} {tx+7} {ty-10} Q{tx+4} {ty-16} {tx+7} {ty-21}"/></g>'
        )
    if name == "heart":
        return (
            f'\n      <path class="heart-a" d="M{hx} {hy} C{hx} {hy-4}, {hx-6} {hy-6}, {hx-6} {hy-1} '
            f'C{hx-6} {hy+3}, {hx} {hy+6}, {hx} {hy+8} C{hx} {hy+6}, {hx+6} {hy+3}, {hx+6} {hy-1} '
            f'C{hx+6} {hy-6}, {hx} {hy-4}, {hx} {hy} Z" fill="#EC6F68"/>'
            f'\n      <path class="heart-b" d="M{hx+18} {hy+8} C{hx+18} {hy+5}, {hx+13.5} {hy+3.5}, {hx+13.5} {hy+7.2} '
            f'C{hx+13.5} {hy+10.2}, {hx+18} {hy+12.5}, {hx+18} {hy+14} C{hx+18} {hy+12.5}, {hx+22.5} {hy+10.2}, {hx+22.5} {hy+7.2} '
            f'C{hx+22.5} {hy+3.5}, {hx+18} {hy+5}, {hx+18} {hy+8} Z" fill="#F49A93"/>'
        )
    return ""


def write_and_verify_svg(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")
    ET.fromstring(content)
    size = path.stat().st_size
    if size > 512 * 1024:
        raise RuntimeError(f"{path.name} exceeded 512 KiB SVG limit ({size} bytes)")
    print(f"  built {path.name:16s} ({size / 1024:5.1f} KiB)")


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    build_logo()
    print(f"  built {'logo.png':16s} ({(ASSETS_DIR / 'logo.png').stat().st_size / 1024:5.1f} KiB)")

    motions = common_motions_css()

    single_states = [
        ("wave", "act-wave"),
        ("code", "act-code"),
        ("read", "act-read"),
        ("run", "act-run"),
        ("heart", "act-heart"),
        ("bow", "act-bow"),
    ]
    for name, act_cls in single_states:
        b64 = base64.b64encode(clean_png_bytes(SRC_DIR / f"{name}.png", SINGLE_RES)).decode("ascii")
        extra = pose_extras(name)
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VIEWBOX_W} {VIEWBOX_H}" preserveAspectRatio="xMaxYMax meet">
  <defs>
    <style>
{motions}
      @media (prefers-reduced-motion: reduce) {{
        .act, .steam-a, .steam-b, .heart-a, .heart-b, .sparkle-a {{ animation: none !important; }}
      }}
    </style>
  </defs>
  <g class="act {act_cls}">
    <image x="{PENGUIN_X}" y="{PENGUIN_Y}" width="{PENGUIN_SIZE}" height="{PENGUIN_SIZE}" href="data:image/png;base64,{b64}"/>{extra}
  </g>
</svg>
"""
        write_and_verify_svg(ASSETS_DIR / f"state-{name}.svg", svg)

    idle_seq = [
        ("excited", "act-excited", 0.0, 16.0),
        ("tea", "act-tea", 16.0, 50.0),
        ("wave", "act-wave", 50.0, 76.0),
        ("heart", "act-heart", 76.0, 100.0),
    ]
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
        slot_css.append(f".is{i} {{ opacity: 0; animation: islot{i} {IDLE_CYCLE_SEC}s linear infinite; }}")
        b64 = base64.b64encode(clean_png_bytes(SRC_DIR / f"{pname}.png", IDLE_RES)).decode("ascii")
        extra = pose_extras(pname)
        idle_layers.append(
            f'  <g class="islot is{i}">\n'
            f'    <g class="act {act_cls}">\n'
            f'      <image x="{PENGUIN_X}" y="{PENGUIN_Y}" width="{PENGUIN_SIZE}" height="{PENGUIN_SIZE}" href="data:image/png;base64,{b64}"/>{extra}\n'
            f'    </g>\n'
            f'  </g>'
        )

    slot_css_str = "\n      ".join(slot_css)
    idle_layers_str = "\n".join(idle_layers)
    idle_svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VIEWBOX_W} {VIEWBOX_H}" preserveAspectRatio="xMaxYMax meet">
  <defs>
    <style>
{motions}
      {slot_css_str}

      @media (prefers-reduced-motion: reduce) {{
        .islot, .act, .steam-a, .steam-b, .heart-a, .heart-b, .sparkle-a {{ animation: none !important; }}
        .is1 {{ opacity: 1 !important; }}
        .is0, .is2, .is3 {{ opacity: 0 !important; }}
      }}
    </style>
  </defs>
{idle_layers_str}
</svg>
"""
    write_and_verify_svg(ASSETS_DIR / "state-idle.svg", idle_svg)


if __name__ == "__main__":
    main()
