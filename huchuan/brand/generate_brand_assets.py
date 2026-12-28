#!/usr/bin/env python3
"""Generate all Huchuan brand and Android icon resources from one geometric master.

The glyph is a custom 180-degree rotational double-arrow symbol (never a
Material Icons swap_horiz path). Because the two arrows are exact rotations
of each other around the glyph centre, their coloured-area centroid is
optically centred by construction.
"""
from __future__ import annotations

import json
import math
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[1]
RES = PROJECT / "work/bada-src/Bada/app/src/main/res"

MASTER_SIZE = 1024
BG = "#EADDFF"
FG = "#625B71"
WHITE = "#FFFFFF"
CORNER_PERCENT = 22.65
CORNER_RADIUS = MASTER_SIZE * CORNER_PERCENT / 100.0

# Glyph local canvas 512x316, symmetric pivot (256,158).
GLYPH_CANVAS = (512, 316)
PIVOT = (256.0, 158.0)
GLYPH_WIDTH = 496.0
GLYPH_HEIGHT = 304.0

# Local-space arrows. Top points right, bottom is its 180-degree rotation.
TOP_ARROW = [(24, 45), (356, 45), (356, 6), (504, 76), (356, 146), (356, 107), (24, 107)]
BOTTOM_ARROW = [(488, 271), (156, 271), (156, 310), (8, 240), (156, 170), (156, 209), (488, 209)]

# Centered path coordinates (origin at the glyph pivot) used by Android vectors
# and the Flutter CustomPainter.
CENTERED_TOP = [(x - 256, y - 158) for x, y in TOP_ARROW]
CENTERED_BOTTOM = [(x - 256, y - 158) for x, y in BOTTOM_ARROW]


def hex_rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


def polygon_path(points: list[tuple[float, float]]) -> str:
    parts = [f"M{points[0][0]:g},{points[0][1]:g}"]
    for x, y in points[1:]:
        parts.append(f"L{x:g},{y:g}")
    parts.append("Z")
    return " ".join(parts)


def draw_glyph_layer(size: int, scale: float, center: tuple[float, float], color: str, ss: int = 4) -> Image.Image:
    """Render the two arrows with supersampling; alpha is the glyph coverage."""
    hi = size * ss
    layer = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    rgb = hex_rgb(color)
    fill = (*rgb, 255)
    for pts in (CENTERED_TOP, CENTERED_BOTTOM):
        scaled = [((cx * scale + center[0]) * ss, (cy * scale + center[1]) * ss) for cx, cy in pts]
        draw.polygon(scaled, fill=fill)
    return layer.resize((size, size), Image.Resampling.LANCZOS)


def rounded_mask(size: int, radius: float, ss: int = 4) -> Image.Image:
    hi = size * ss
    mask = Image.new("L", (hi, hi), 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle((0, 0, hi - 1, hi - 1), radius=radius * ss, fill=255)
    return mask.resize((size, size), Image.Resampling.LANCZOS)


def circle_mask(size: int, ss: int = 4) -> Image.Image:
    hi = size * ss
    mask = Image.new("L", (hi, hi), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse((0, 0, hi - 1, hi - 1), fill=255)
    return mask.resize((size, size), Image.Resampling.LANCZOS)


def make_master(size: int = MASTER_SIZE, rounded: bool = True, glyph_color: str = FG, bg_color: str | None = BG) -> Image.Image:
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    if bg_color is not None:
        bg_rgb = hex_rgb(bg_color)
        bg = Image.new("RGBA", (size, size), (*bg_rgb, 255))
        if rounded:
            mask = rounded_mask(size, CORNER_RADIUS * size / MASTER_SIZE)
            bg.putalpha(mask)
        canvas = bg
    glyph_scale = (size * 0.50) / GLYPH_WIDTH
    layer = draw_glyph_layer(size, glyph_scale, (size / 2.0, size / 2.0), glyph_color)
    canvas.alpha_composite(layer)
    return canvas


def write_svgs() -> None:
    top = polygon_path(TOP_ARROW)
    bottom = polygon_path(BOTTOM_ARROW)
    scale = 512.0 / GLYPH_WIDTH
    master_svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">
  <title>互传 Huchuan 品牌母版</title>
  <rect width="1024" height="1024" rx="{CORNER_RADIUS:.3f}" ry="{CORNER_RADIUS:.3f}" fill="{BG}"/>
  <g fill="{FG}" transform="translate(512 512) scale({scale:.10f}) translate(-256 -158)">
    <path d="{top}"/>
    <path d="{bottom}"/>
  </g>
</svg>
'''
    maskable_svg = master_svg.replace(
        f'<rect width="1024" height="1024" rx="{CORNER_RADIUS:.3f}" ry="{CORNER_RADIUS:.3f}" fill="{BG}"/>',
        f'<rect width="1024" height="1024" fill="{BG}"/>',
    ).replace("<title>互传 Huchuan 品牌母版</title>", "<title>互传 Huchuan maskable 方图</title>")
    glyph_svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="512" height="316" viewBox="0 0 512 316">
  <title>互传 Huchuan 双箭头字形</title>
  <g fill="{FG}">
    <path d="{top}"/>
    <path d="{bottom}"/>
  </g>
</svg>
'''
    (ROOT / "master/huchuan-brand-master.svg").write_text(master_svg, encoding="utf-8")
    (ROOT / "master/huchuan-brand-maskable.svg").write_text(maskable_svg, encoding="utf-8")
    (ROOT / "master/huchuan-brand-glyph.svg").write_text(glyph_svg, encoding="utf-8")


def vector_xml(size: int, glyph_color: str, glyph_width: float) -> str:
    scale = glyph_width / GLYPH_WIDTH
    center = size / 2.0
    top = polygon_path(CENTERED_TOP)
    bottom = polygon_path(CENTERED_BOTTOM)
    return f'''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="{size}dp"
    android:height="{size}dp"
    android:viewportWidth="{size}"
    android:viewportHeight="{size}">
    <group
        android:translateX="{center:g}"
        android:translateY="{center:g}"
        android:scaleX="{scale:.10f}"
        android:scaleY="{scale:.10f}">
        <path
            android:fillColor="{glyph_color}"
            android:pathData="{top}" />
        <path
            android:fillColor="{glyph_color}"
            android:pathData="{bottom}" />
    </group>
</vector>
'''


def build_vectors() -> None:
    # Adaptive foreground: 108dp canvas, central 72dp visible -> glyph width 36dp = 50%.
    (RES / "drawable/ic_launcher_foreground.xml").write_text(vector_xml(108, FG, 36.0), encoding="utf-8")
    (RES / "drawable/ic_launcher_monochrome.xml").write_text(vector_xml(108, "#FFFFFFFF", 36.0), encoding="utf-8")
    # Notification and QS: 24dp transparent, pure white, 20dp wide to keep strokes legible.
    notif = vector_xml(24, "#FFFFFFFF", 20.0)
    for path in (
        RES / "drawable/ic_stat_huchuan.xml",
        RES / "drawable/ic_qs_huchuan.xml",
        PROJECT / "work/bada-src/Bada/catshare/src/main/res/drawable/ic_stat_huchuan.xml",
        PROJECT / "work/bada-src/Bada/service-android/src/main/res/drawable/ic_stat_huchuan.xml",
    ):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(notif, encoding="utf-8")
    # BrandMark vector layers for native residual layouts.
    glyph44 = vector_xml(44, FG, 22.0)
    (RES / "drawable/ic_huchuan_mark_glyph.xml").write_text(glyph44, encoding="utf-8")
    (RES / "drawable/ic_huchuan_brand_mark.xml").write_text(
        f'''<?xml version="1.0" encoding="utf-8"?>
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
    <item>
        <shape android:shape="rectangle">
            <solid android:color="{BG}" />
            <corners android:radius="10dp" />
        </shape>
    </item>
    <item android:drawable="@drawable/ic_huchuan_mark_glyph" />
</layer-list>
''',
        encoding="utf-8",
    )


def build_adaptive_xml() -> None:
    v26 = '''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/ic_launcher_background" />
    <foreground android:drawable="@drawable/ic_launcher_foreground" />
</adaptive-icon>
'''
    v33 = '''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/ic_launcher_background" />
    <foreground android:drawable="@drawable/ic_launcher_foreground" />
    <monochrome android:drawable="@drawable/ic_launcher_monochrome" />
</adaptive-icon>
'''
    for v, body in (("v26", v26), ("v31", v26), ("v33", v33)):
        for name in ("ic_launcher", "ic_launcher_round"):
            p = RES / f"mipmap-anydpi-{v}/{name}.xml"
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(body, encoding="utf-8")
    # Remove obsolete XML legacy placeholders; API 24-25 now use real PNGs.
    for name in ("ic_launcher.xml", "ic_launcher_round.xml"):
        p = RES / "mipmap" / name
        if p.exists():
            p.unlink()


def build_legacy_pngs() -> None:
    master = Image.open(ROOT / "master/huchuan-brand-master.png").convert("RGBA")
    full = Image.open(ROOT / "master/huchuan-brand-maskable.png").convert("RGBA")
    sizes = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
    for density, px in sizes.items():
        d = RES / f"mipmap-{density}"
        d.mkdir(parents=True, exist_ok=True)
        launcher = master.resize((px, px), Image.Resampling.LANCZOS)
        launcher.save(d / "ic_launcher.png", optimize=True)
        round_art = full.resize((px, px), Image.Resampling.LANCZOS)
        mask = circle_mask(px)
        round_art.putalpha(mask)
        round_art.save(d / "ic_launcher_round.png", optimize=True)


def save_preview(image: Image.Image, name: str) -> None:
    image.save(ROOT / "previews" / name, optimize=True)


def build_previews() -> None:
    master = Image.open(ROOT / "master/huchuan-brand-master.png").convert("RGBA")
    maskable = Image.open(ROOT / "master/huchuan-brand-maskable.png").convert("RGBA")

    # Launcher mask previews from the same full-bleed artwork.
    for name, mask in (
        ("mask-circle.png", circle_mask(MASTER_SIZE)),
        ("mask-rounded.png", rounded_mask(MASTER_SIZE, CORNER_RADIUS)),
        ("mask-square.png", Image.new("L", (MASTER_SIZE, MASTER_SIZE), 255)),
    ):
        p = maskable.copy()
        p.putalpha(mask)
        save_preview(p, name)

    # Android 13 monochrome layer preview.
    mono = draw_glyph_layer(
        MASTER_SIZE,
        0.50 * MASTER_SIZE / GLYPH_WIDTH,
        (MASTER_SIZE / 2.0, MASTER_SIZE / 2.0),
        "#FFFFFFFF",
    )
    save_preview(mono, "android13-monochrome.png")
    mono_bg = Image.new("RGBA", (MASTER_SIZE, MASTER_SIZE), (0x67, 0x5A, 0x79, 255))
    mono_bg.alpha_composite(mono)
    save_preview(mono_bg, "android13-monochrome-preview.png")

    # Notification icon: actual 24x24 PNG plus enlarged inspection sheet.
    notif = draw_glyph_layer(24, 20.0 / GLYPH_WIDTH, (12, 12), "#FFFFFFFF")
    notif.save(ROOT / "derived/ic_stat_huchuan-24.png")
    notif_bg = Image.new("RGBA", (24, 24), (0x1B, 0x1B, 0x1F, 255))
    notif_bg.alpha_composite(notif)
    save_preview(notif_bg.resize((240, 240), Image.Resampling.NEAREST), "notification-24-preview.png")

    # QS tile preview: white glyph centred on a tonal tile surface.
    qs = Image.new("RGBA", (108, 108), (0x4F, 0x37, 0x86, 255))
    d = ImageDraw.Draw(qs)
    d.rounded_rectangle((0, 0, 107, 107), radius=28, fill=(0x67, 0x5A, 0x79, 255))
    glyph = draw_glyph_layer(108, 20.0 / GLYPH_WIDTH * 2.0, (54, 54), "#FFFFFFFF")
    qs.alpha_composite(glyph)
    save_preview(qs, "qs-tile-108.png")

    # BrandMark rendered at 44dp (4x = 176px inspection output).
    brand = Image.new("RGBA", (176, 176), (255, 255, 255, 0))
    bg_layer = Image.new("RGBA", (176, 176), (*hex_rgb(BG), 255))
    bg_layer.putalpha(rounded_mask(176, 176 * CORNER_PERCENT / 100.0))
    brand.alpha_composite(bg_layer)
    brand.alpha_composite(draw_glyph_layer(176, 88.0 / GLYPH_WIDTH, (88, 88), FG))
    save_preview(brand, "brandmark-44dp-4x.png")

    # Contact sheet for quick human inspection.
    sheet = Image.new("RGBA", (1120, 300), (245, 245, 248, 255))
    thumbs = [master, Image.open(ROOT / "previews/mask-circle.png"), Image.open(ROOT / "previews/mask-rounded.png"), mono_bg]
    for i, img in enumerate(thumbs):
        sheet.alpha_composite(img.resize((240, 240), Image.Resampling.LANCZOS), (20 + i * 270, 30))
    sheet.save(ROOT / "previews/brand-contact-sheet.png", optimize=True)


def compute_metrics() -> dict:
    mask = draw_glyph_layer(
        MASTER_SIZE,
        0.50 * MASTER_SIZE / GLYPH_WIDTH,
        (MASTER_SIZE / 2.0, MASTER_SIZE / 2.0),
        WHITE,
    )
    alpha = np.asarray(mask)[:, :, 3].astype(np.float64) / 255.0
    ys, xs = np.mgrid[0:MASTER_SIZE, 0:MASTER_SIZE]
    mass = alpha.sum()
    cx = float((alpha * xs).sum() / mass) + 0.5
    cy = float((alpha * ys).sum() / mass) + 0.5
    threshold = np.argwhere(alpha > 0.5)
    min_y, min_x = threshold.min(axis=0)
    max_y, max_x = threshold.max(axis=0)
    width = max_x - min_x + 1
    height = max_y - min_y + 1
    offset = math.hypot(cx - MASTER_SIZE / 2.0, cy - MASTER_SIZE / 2.0)
    metrics = {
        "canvas_px": MASTER_SIZE,
        "background": BG,
        "glyph": FG,
        "corner_radius_percent": CORNER_PERCENT,
        "corner_radius_px": round(CORNER_RADIUS, 3),
        "glyph_bbox_px": [int(min_x), int(min_y), int(max_x), int(max_y)],
        "glyph_width_px": int(width),
        "glyph_height_px": int(height),
        "glyph_longest_side_percent": round(max(width, height) / MASTER_SIZE * 100.0, 3),
        "centroid_px": [round(cx, 3), round(cy, 3)],
        "centroid_offset_px": round(offset, 4),
        "centroid_offset_percent": round(offset / MASTER_SIZE * 100.0, 4),
        "adaptive_visible_viewport_dp": 72,
        "adaptive_foreground_glyph_width_dp": 36,
        "adaptive_glyph_visible_percent": 50.0,
        "maskable_safe_circle_diameter_percent": 80.0,
        "maskable_glyph_corner_radius_px": round(
            math.hypot(width / 2.0, height / 2.0), 2
        ),
        "maskable_safe_circle_radius_px": 0.40 * MASTER_SIZE,
        "notification_glyph_width_dp": 20,
        "legacy_sizes_px": [48, 72, 96, 144, 192],
    }
    assert 0.48 * MASTER_SIZE <= max(width, height) <= 0.52 * MASTER_SIZE
    assert offset / MASTER_SIZE <= 0.005
    assert metrics["maskable_glyph_corner_radius_px"] < metrics["maskable_safe_circle_radius_px"]
    return metrics


def main() -> None:
    ROOT.joinpath("master").mkdir(parents=True, exist_ok=True)
    ROOT.joinpath("previews").mkdir(parents=True, exist_ok=True)
    ROOT.joinpath("derived").mkdir(parents=True, exist_ok=True)

    master = make_master(MASTER_SIZE, rounded=True)
    maskable = make_master(MASTER_SIZE, rounded=False)
    glyph = draw_glyph_layer(MASTER_SIZE, 0.50 * MASTER_SIZE / GLYPH_WIDTH, (512, 512), FG)
    master.save(ROOT / "master/huchuan-brand-master.png", optimize=True)
    maskable.save(ROOT / "master/huchuan-brand-maskable.png", optimize=True)
    glyph.save(ROOT / "master/huchuan-brand-glyph.png", optimize=True)
    write_svgs()

    metrics = compute_metrics()
    (ROOT / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    build_vectors()
    build_adaptive_xml()
    build_legacy_pngs()
    build_previews()
    print(json.dumps(metrics, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()