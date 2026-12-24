#!/usr/bin/env python3
"""Builds product WebP images, category collages and hero slideshow video from real photos in photos/.
Every photos/<key>.jpg becomes images/products/<key>.webp. Requires Pillow + ffmpeg. Run: python make_media.py"""
import os, glob, subprocess, shutil
from PIL import Image, ImageDraw, ImageFilter

os.makedirs("images/products", exist_ok=True)
BG = (11, 11, 15)
# category card image -> photo keys used in its collage
COLLAGES = {
    "pod": ["voopoo-drag-6", "oxva-xlim", "uwell-caliburn-g5-lite"],
    "shisha": ["crown-bar-60k", "crown-bar-40k", "al-fakher-crystal-8k", "mazaya-80k", "kief-35k"],
    "strong": ["vozol-star-40k", "waka-50k", "elf-bar-ice-king", "tugboat-12k", "lost-mary-35k"],
    "disposable": ["elf-bar-bc10k", "geek-bar-pulse", "hqd-6000", "nasty-8k", "silvaper-sv-24k"],
    "zero": ["hqd-zero-8k"],
}
# hero video slides (after the brand lineup slide)
SLIDES = [["elf-bar-bc10k", "vozol-star-40k", "geek-bar-pulse"], ["crown-bar-60k", "mazaya-80k", "kief-35k"], ["waka-50k", "elf-bar-ice-king", "tugboat-12k"],
          ["iget-bar-pro", "lost-mary-35k", "yuoto-2500"], ["voopoo-drag-6", "oxva-xlim", "uwell-caliburn-g5-lite"]]

def edge_color(im):
    w, h = im.size; px = [im.getpixel(p) for p in [(2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3)]]
    return tuple(sum(c[i] for c in px) // 4 for i in range(3))

def fit(im, w, h):
    im = im.copy(); im.thumbnail((w, h), Image.LANCZOS)
    c = Image.new("RGB", (w, h), edge_color(im)); c.paste(im, ((w - im.width) // 2, (h - im.height) // 2)); return c

def row(imgs, W, H, pad=30, r=24):
    base = Image.new("RGB", (W, H), BG)
    cw = (W - pad * (len(imgs) + 1)) // len(imgs); ch = H - 2 * pad
    m = Image.new("L", (cw, ch), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, cw - 1, ch - 1), r, fill=255)
    for i, im in enumerate(imgs):
        base.paste(fit(im, cw, ch), (pad + i * (cw + pad), pad), m)
    return base

prods = {}
for p in sorted(glob.glob("photos/*.jpg")):
    k = os.path.splitext(os.path.basename(p))[0]
    prods[k] = Image.open(p).convert("RGB")
    fit(prods[k], 800, 800).save(f"images/products/{k}.webp", quality=86, method=6)

for cat, keys in COLLAGES.items():
    imgs = [prods[k] for k in keys if k in prods]
    if imgs:
        if len(imgs) == 1:  # single product: centred on dark banner
            b = Image.new("RGB", (1312, 340), BG); t = fit(imgs[0], 300, 300); b.paste(t, ((1312 - 300) // 2, 20)); b.save(f"images/{cat}.webp", quality=85)
        else:
            row(imgs, 1312, 340, 14, 14).save(f"images/{cat}.webp", quality=85)

# hero slides 1280x480
W, H = 1280, 480
lineup = Image.open("images/hero.webp").convert("RGB")
s1 = lineup.resize((W, H)).filter(ImageFilter.GaussianBlur(30)).point(lambda v: v // 3)
l = lineup.resize((W, int(lineup.height * W / lineup.width)), Image.LANCZOS); s1.paste(l, (0, (H - l.height) // 2))
slides = [s1] + [row([prods[k] for k in ks], W, H) for ks in SLIDES if all(k in prods for k in ks)]
os.makedirs("/tmp/fv", exist_ok=True)
for i, s in enumerate(slides): s.save(f"/tmp/fv/s{i}.png")
slides[1 if len(slides) > 1 else 0].save("images/hero-poster.webp", quality=80)

if shutil.which("ffmpeg") and len(slides) > 1:
    D, X = 2.4, 0.5  # seconds per slide, crossfade
    inputs = []
    for i in list(range(len(slides))) + [0]: inputs += ["-loop", "1", "-t", str(D), "-i", f"/tmp/fv/s{i}.png"]
    n = len(slides) + 1; f = ""; last = "0:v"
    for i in range(1, n):
        f += f"[{last}][{i}:v]xfade=transition=fade:duration={X}:offset={i * (D - X):.2f}[x{i}];"; last = f"x{i}"
    f += f"[{last}]fps=24,format=yuv420p[v]"; T = f"{(n - 1) * (D - X):.2f}"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", f, "-map", "[v]", "-t", T,
                    "-c:v", "libvpx-vp9", "-crf", "44", "-b:v", "0", "-row-mt", "1", "-an", "images/hero.webm"], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "images/hero.webm", "-c:v", "libx264", "-crf", "31", "-preset", "slow",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", "images/hero.mp4"], check=True)
print("media done:", len(prods), "products; webm", os.path.getsize("images/hero.webm"), "mp4", os.path.getsize("images/hero.mp4"))
