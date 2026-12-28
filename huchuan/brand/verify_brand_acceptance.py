#!/usr/bin/env python3
"""Offline acceptance checks for the Huchuan brand master and derived assets."""
from pathlib import Path
import json, re, sys
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
BRAND = ROOT / "work/huchuan-brand"
PREV = BRAND / "previews"
RES = ROOT / "work/bada-src/Bada/app/src/main/res"
BG = (0xEA, 0xDD, 0xFF)
FG = (0x62, 0x5B, 0x71)
checks = []

def check(name, ok, detail=""):
    checks.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + ((" :: " + detail) if detail else ""))

m = json.loads((BRAND / "metrics.json").read_text())
check("master canvas 1024", m["canvas_px"] == 1024, str(m["canvas_px"]))
check("background #EADDFF", m["background"].upper() == "#EADDFF", m["background"])
check("glyph #625B71", m["glyph"].upper() == "#625B71", m["glyph"])
check("corner radius 22.65%", abs(m["corner_radius_percent"] - 22.65) < 0.001, str(m["corner_radius_percent"]))
check("longest side 48-52%", 48 <= m["glyph_longest_side_percent"] <= 52, f'{m["glyph_longest_side_percent"]}%')
check("target ~50%", abs(m["glyph_longest_side_percent"] - 50) <= 1, f'{m["glyph_longest_side_percent"]}%')
check("centroid offset <= 0.5%", m["centroid_offset_percent"] <= 0.5, f'{m["centroid_offset_percent"]}%')
check("maskable glyph within 80% safe circle", m["maskable_glyph_corner_radius_px"] < m["maskable_safe_circle_radius_px"],
      f'{m["maskable_glyph_corner_radius_px"]} < {m["maskable_safe_circle_radius_px"]}')
check("adaptive visible 50%", abs(m["adaptive_glyph_visible_percent"] - 50.0) < 0.01, f'{m["adaptive_glyph_visible_percent"]}%')
check("notification width 20dp", m["notification_glyph_width_dp"] == 20, str(m["notification_glyph_width_dp"]))

master = Image.open(BRAND / "master/huchuan-brand-master.png").convert("RGBA")
check("master image 1024x1024", master.size == (1024, 1024), str(master.size))
check("master corner background", master.getpixel((0, 0))[:3] == BG and master.getpixel((1023, 0))[:3] == BG, str(master.getpixel((0, 0))))
px = master.load()
xs, ys, n, sx, sy = [], [], 0, 0.0, 0.0
for y in range(master.height):
    for x in range(master.width):
        if px[x, y][:3] == FG:
            xs.append(x); ys.append(y); n += 1; sx += x; sy += y
w = max(xs) - min(xs) + 1; h = max(ys) - min(ys) + 1
long_pct = max(w, h) / 1024 * 100
cx, cy = sx / n, sy / n
off_pct = max(abs(cx - 511.5), abs(cy - 511.5)) / 1024 * 100
check("measured longest side 48-52%", 48 <= long_pct <= 52, f"{long_pct:.3f}%")
check("measured centroid offset <= 0.5%", off_pct <= 0.5, f"{off_pct:.4f}%")
check("measured glyph pixel count", n > 0, str(n))

maskable = Image.open(BRAND / "master/huchuan-brand-maskable.png").convert("RGBA")
check("maskable square 1024", maskable.size == (1024, 1024), str(maskable.size))
check("maskable full-bleed corners", all(maskable.getpixel(p)[:3] == BG for p in [(0,0),(1023,0),(0,1023),(1023,1023)]))
mx, my = [], []
for y in range(maskable.height):
    for x in range(maskable.width):
        if maskable.getpixel((x, y))[:3] == FG:
            mx.append(x); my.append(y)
mxmin, mxmax, mymin, mymax = min(mx), max(mx), min(my), max(my)
# farthest glyph pixel corner from center must remain inside 80% safe-circle radius
r = max(((x - 511.5) ** 2 + (y - 511.5) ** 2) ** 0.5 for x, y in zip(mx, my))
check("maskable glyph inside 80% safe circle", r < 0.40 * 1024, f"{r:.2f} < {0.40*1024:.1f}")

for name in ["mask-circle.png", "mask-rounded.png", "mask-square.png", "android13-monochrome.png",
             "android13-monochrome-preview.png", "notification-24-preview.png", "qs-tile-108.png",
             "brandmark-44dp-4x.png", "brand-contact-sheet.png", "main-light.png", "main-dark.png"]:
    p = PREV / name
    check(f"preview exists: {name}", p.is_file() and p.stat().st_size > 0)
for name in ["mask-circle.png", "mask-rounded.png", "mask-square.png"]:
    im = Image.open(PREV / name).convert("RGBA")
    pts = [(x, y) for y in range(im.height) for x in range(im.width) if im.getpixel((x, y))[:3] == FG and im.getpixel((x, y))[3] > 0]
    check(f"mask no clipping: {name}", bool(pts) and all(16 < x < im.width - 16 and 16 < y < im.height - 16 for x, y in pts),
          f"{len(pts)} glyph px")
for name in ["main-light.png", "main-dark.png"]:
    im = Image.open(PREV / name)
    check(f"main screen size: {name}", im.size[0] >= 360 and im.size[1] >= 800, str(im.size))

# Android resources
fg = (RES / "drawable/ic_launcher_foreground.xml").read_text()
mono = (RES / "drawable/ic_launcher_monochrome.xml").read_text()
stat = (RES / "drawable/ic_stat_huchuan.xml").read_text()
qs = (RES / "drawable/ic_qs_huchuan.xml").read_text()
check("adaptive foreground 108dp", 'android:width="108dp"' in fg and 'android:height="108dp"' in fg)
check("adaptive foreground glyph color", 'android:fillColor="#625B71"' in fg)
scale_match = re.search(r'android:scaleX="([0-9.]+)"', fg)
check(
    "adaptive foreground scale yields 50% of 72dp",
    scale_match is not None and abs(float(scale_match.group(1)) * 20.0 - 36.0) < 0.2,
    scale_match.group(1) if scale_match else "missing",
)
check("monochrome white glyph", 'android:fillColor="#FFFFFFFF"' in mono)
check("notification and QS 24dp white", 'android:width="24dp"' in stat and 'android:width="24dp"' in qs and '#FFFFFFFF' in stat and '#FFFFFFFF' in qs)
for bucket in ["v26", "v31", "v33"]:
    for name in ["ic_launcher.xml", "ic_launcher_round.xml"]:
        text = (RES / f"mipmap-anydpi-{bucket}/{name}").read_text()
        ok = "ic_launcher_background" in text and "ic_launcher_foreground" in text and "system_accent1_600" not in text
        if bucket == "v33": ok = ok and "ic_launcher_monochrome" in text
        check(f"{bucket}/{name} unified bg/fg", ok)
for d in ["mdpi", "hdpi", "xhdpi", "xxhdpi", "xxxhdpi"]:
    for n in ["ic_launcher.png", "ic_launcher_round.png"]:
        p = RES / f"mipmap-{d}/{n}"
        check(f"legacy icon {d}/{n}", p.is_file() and p.stat().st_size > 0)

failed = [c for c in checks if not c[1]]
print(f"\n{len(checks) - len(failed)}/{len(checks)} checks passed")
sys.exit(1 if failed else 0)
