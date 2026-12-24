#!/usr/bin/env python3
"""Builds product WebP images, home-page category collages and the hero slideshow video from real photos in photos/.
Every photos/<key>.jpg becomes images/products/<key>.webp. Requires Pillow + ffmpeg. Run: python make_media.py"""
import os, glob, subprocess, shutil
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

os.makedirs("images/products", exist_ok=True)
BG = (11, 11, 15)
# home-page category card image -> (size, photo keys)
COLLAGES = {
    "disposable": ((1200, 480), ["elf-bar-bc10k", "geek-bar-pulse", "ghost-pro-3500"]),
    "strong":     ((1200, 480), ["vozol-star-40k", "waka-50k", "elf-bar-ice-king"]),
    "shisha":     ((1200, 480), ["crown-bar-60k", "mazaya-80k", "kief-35k"]),
    "zero":       ((1200, 480), ["hqd-zero-8k"]),
    "pod":        ((1800, 560), ["voopoo-drag-6", "oxva-xlim", "uwell-caliburn-g5-lite"]),
}
# hero video slides (real photos only)
ORDER = ["crown-bar-60k", "crown-bar-40k", "al-fakher-crystal-8k", "mazaya-80k", "mazaya-50k", "kief-35k",
         "elf-bar-bc10k", "geek-bar-pulse", "ghost-pro-3500", "hqd-6000", "pod-salt-10k", "nasty-8k", "silvaper-sv-24k",
         "vozol-star-40k", "waka-50k", "elf-bar-ice-king", "tugboat-12k", "lost-mary-35k", "yuoto-2500", "hqd-1200-black-ice",
         "iget-bar-pro", "ignite-v300", "hqd-zero-8k", "voopoo-drag-6", "oxva-xlim", "uwell-caliburn-g5-lite"]
SLIDES = [ORDER[i:i + 3] for i in range(0, len(ORDER), 3)]  # every real photo appears in the hero video
HW, HH = 1600, 600  # hero size

def edge_color(im):
    w, h = im.size; px = [im.getpixel(p) for p in [(2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3)]]
    return tuple(sum(c[i] for c in px) // 4 for i in range(3))

def fit(im, w, h):
    """Contain on flat edge colour (used for square product images)."""
    im = im.copy(); im.thumbnail((w, h), Image.LANCZOS)
    c = Image.new("RGB", (w, h), edge_color(im)); c.paste(im, ((w - im.width) // 2, (h - im.height) // 2)); return c

def tile(im, w, h):
    """Whole photo (never cropped) over a blurred, darkened cover of itself - no flat bars."""
    s = max(w / im.width, h / im.height)
    bg = im.resize((max(w, round(im.width * s)), max(h, round(im.height * s))), Image.LANCZOS)
    l, t = (bg.width - w) // 2, (bg.height - h) // 2
    bg = bg.crop((l, t, l + w, t + h)).filter(ImageFilter.GaussianBlur(28)); bg = ImageEnhance.Brightness(bg).enhance(0.45)
    fg = im.copy(); fg.thumbnail((w, h), Image.LANCZOS)
    bg.paste(fg, ((w - fg.width) // 2, (h - fg.height) // 2)); return bg

def row(imgs, W, H, pad=12, r=14):
    base = Image.new("RGB", (W, H), BG)
    cw = (W - pad * (len(imgs) + 1)) // len(imgs); ch = H - 2 * pad
    m = Image.new("L", (cw, ch), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, cw - 1, ch - 1), r, fill=255)
    for i, im in enumerate(imgs):
        base.paste(tile(im, cw, ch), (pad + i * (cw + pad), pad), m)
    return base

def sharpen(im): return im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))

prods = {}
for p in sorted(glob.glob("photos/*.jpg")):
    k = os.path.splitext(os.path.basename(p))[0]
    prods[k] = Image.open(p).convert("RGB")
    sharpen(fit(prods[k], 800, 800)).save(f"images/products/{k}.webp", quality=88, method=6)

for cat, ((w, h), keys) in COLLAGES.items():
    imgs = [prods[k] for k in keys if k in prods]
    if not imgs: continue
    img = tile(imgs[0], w, h) if len(imgs) == 1 else row(imgs, w, h)
    sharpen(img).save(f"images/{cat}.webp", quality=88, method=6)

slides = [sharpen(row([prods[k] for k in ks], HW, HH, 20, 22)) for ks in SLIDES if all(k in prods for k in ks)]
slides[0].save("images/hero-poster.webp", quality=88, method=6)
os.makedirs("/tmp/fv", exist_ok=True)
for i, s in enumerate(slides): s.save(f"/tmp/fv/s{i}.png")

if shutil.which("ffmpeg") and len(slides) > 1:
    D, X = 2.2, 0.4  # seconds per slide, crossfade
    inputs = []
    for i in list(range(len(slides))) + [0]: inputs += ["-loop", "1", "-t", str(D), "-i", f"/tmp/fv/s{i}.png"]
    n = len(slides) + 1; f = ""; last = "0:v"
    for i in range(1, n):
        f += f"[{last}][{i}:v]xfade=transition=fade:duration={X}:offset={i * (D - X):.2f}[x{i}];"; last = f"x{i}"
    f += f"[{last}]scale=1280:480:flags=lanczos,fps=24,format=yuv420p[v]"; T = f"{(n - 1) * (D - X):.2f}"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", f, "-map", "[v]", "-t", T,
                    "-c:v", "libx264", "-crf", "31", "-preset", "veryslow", "-tune", "stillimage", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", "-an", "images/hero.mp4"], check=True)
print("media done:", len(prods), "products; mp4", os.path.getsize("images/hero.mp4"))
