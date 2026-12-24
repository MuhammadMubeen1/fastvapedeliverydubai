#!/usr/bin/env python3
"""Builds product WebP images, pod category collage and hero slideshow video from real photos in photos/.
Requires Pillow + ffmpeg. Run: python make_media.py"""
import os, subprocess, shutil
from PIL import Image, ImageDraw, ImageFilter

os.makedirs("images/products", exist_ok=True)
PH = "photos"
# product image key -> source photo (add more real photos here, then rerun)
PHOTOS = {"voopoo-drag-6": "voopoo-drag-6.jpg", "oxva-xlim": "oxva-xlim.jpg", "uwell-caliburn-g5-lite": "uwell-caliburn-g5-lite.jpg"}
BG = (11, 11, 15)

def square(src, size=600):
    im = Image.open(src).convert("RGB"); im.thumbnail((size, size), Image.LANCZOS)
    c = Image.new("RGB", (size, size), im.getpixel((2, 2))); c.paste(im, ((size - im.width) // 2, (size - im.height) // 2)); return c

def card(im, w, h, r=24):
    im = im.copy(); im.thumbnail((w, h), Image.LANCZOS)
    c = Image.new("RGB", (w, h), im.getpixel((2, 2))); c.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); return c, m

def row(imgs, W, H, pad=30):
    base = Image.new("RGB", (W, H), BG)
    cw = (W - pad * (len(imgs) + 1)) // len(imgs); ch = H - 2 * pad
    for i, im in enumerate(imgs):
        c, m = card(im, cw, ch); base.paste(c, (pad + i * (cw + pad), pad), m)
    return base

prods = {}
for k, f in PHOTOS.items():
    p = os.path.join(PH, f)
    if os.path.exists(p):
        prods[k] = square(p); prods[k].save(f"images/products/{k}.webp", quality=80)

# pod category collage (656x170 card ratio, rendered 2x)
if prods:
    row(list(prods.values()), 1312, 340, 16).save("images/pod.webp", quality=80)

# hero slides 1280x480: brand lineup + real pod photos
W, H = 1280, 480
lineup = Image.open("images/hero.webp").convert("RGB")
s1 = Image.new("RGB", (W, H), BG); l = lineup.resize((W, int(lineup.height * W / lineup.width)), Image.LANCZOS)
s1.paste(lineup.resize((W, H)).filter(ImageFilter.GaussianBlur(30)).point(lambda v: v // 3)); s1.paste(l, (0, (H - l.height) // 2))
slides = [s1]
if prods: slides.append(row(list(prods.values()), W, H))
os.makedirs("/tmp/fv", exist_ok=True)
for i, s in enumerate(slides): s.save(f"/tmp/fv/s{i}.png")
s1.save("images/hero-poster.webp", quality=78)

if shutil.which("ffmpeg") and len(slides) > 1:
    # 2.5s per slide with 0.6s crossfade, looped; VP9 low bitrate (<800KB)
    inputs = []; [inputs.extend(["-loop", "1", "-t", "2.5", "-i", f"/tmp/fv/s{i}.png"]) for i in range(len(slides))]
    inputs.extend(["-loop", "1", "-t", "2.5", "-i", "/tmp/fv/s0.png"])
    n = len(slides) + 1; f = ""; last = "0:v"
    for i in range(1, n):
        f += f"[{last}][{i}:v]xfade=transition=fade:duration=0.6:offset={i * 1.9:.1f}[x{i}];"; last = f"x{i}"
    f += f"[{last}]fps=24,format=yuv420p[v]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", f, "-map", "[v]", "-t", f"{(n - 1) * 1.9:.1f}",
                    "-c:v", "libvpx-vp9", "-b:v", "350k", "-an", "images/hero.webm"], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "images/hero.webm", "-c:v", "libx264", "-crf", "30", "-preset", "slow",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", "images/hero.mp4"], check=True)
print("media done:", list(prods), os.path.getsize("images/hero.webm") if os.path.exists("images/hero.webm") else 0)
