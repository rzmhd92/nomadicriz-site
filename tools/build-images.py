"""Regenerate web images from source/DSCF7154.JPG (not deployed).
Usage: python3 tools/build-images.py [--og-only | --logo-only]   (needs Pillow; fontTools+brotli for the social image text)
  --og-only    only the social preview image
  --logo-only  only the Sparkdrop logo tiles (from source/sparkdrop-icon.png)
All outputs are saved without EXIF/GPS/ICC metadata."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import io, sys

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "source" / "DSCF7154.JPG"
OUT = ROOT / "assets" / "img"
OUT.mkdir(parents=True, exist_ok=True)

OG_ONLY = "--og-only" in sys.argv
LOGO_ONLY = "--logo-only" in sys.argv

# Sparkdrop logo tile for the card icon box (42 CSS px at its largest) at 1x/2x/3x
if not OG_ONLY:
    logo = Image.open(ROOT / "source" / "sparkdrop-icon.png").convert("RGB")
    for px in (42, 84, 126):
        im = logo.resize((px, px), Image.LANCZOS); im.info = {}
        im.save(OUT / f"sparkdrop-icon-{px}.png", "PNG", optimize=True)
        im.save(OUT / f"sparkdrop-icon-{px}.webp", "WEBP", lossless=True, method=6)
if LOGO_ONLY:
    print("done (logo only)"); sys.exit(0)

src = Image.open(SRC).convert("RGB")  # convert drops EXIF; we never pass exif= on save
W, H = src.size  # 6240 x 3512

def save(img, name, jq=80, wq=74):
    img = img.copy(); img.info = {}
    img.save(OUT / f"{name}.jpg", "JPEG", quality=jq, optimize=True, progressive=True)
    img.save(OUT / f"{name}.webp", "WEBP", quality=wq, method=6)

# Landscape set
for w in (() if OG_ONLY else (1000, 1600, 2400)):
    h = round(H * w / W)
    save(src.resize((w, h), Image.LANCZOS), f"padar-{w}")

# Portrait 9:16 crop centred on the person (face at ~39% of width)
pw = round(H * 9 / 16)
cx = int(W * 0.395)
x0 = max(0, min(W - pw, cx - pw // 2))
portrait = src.crop((x0, 0, x0 + pw, H))
for w in (() if OG_ONLY else (800, 1200, 1600)):
    save(portrait.resize((w, round(H * w / pw)), Image.LANCZOS), f"padar-portrait-{w}", jq=78, wq=72)

# Social preview 1200x630 (keeps the bottom so the feet stay in)
oh = round(W * 630 / 1200)
og = src.crop((0, H - oh, W, H)).resize((1200, 630), Image.LANCZOS)
shade = Image.new("L", (1200, 630))
sd = ImageDraw.Draw(shade)
for x in range(1200):
    t = max(0.0, (x - 560) / 640)
    sd.line([(x, 0), (x, 630)], fill=int(40 + 150 * min(1, t * 1.6)))
og = Image.composite(Image.new("RGB", og.size, (8, 10, 18)), og, shade)
try:
    from fontTools.ttLib import TTFont
    def load(path, size):
        f = TTFont(path); buf = io.BytesIO(); f.flavor = None; f.save(buf); buf.seek(0)
        return ImageFont.truetype(buf, size)
    title = load(ROOT / "assets/fonts/anton.woff2", 124)
    tag = load(ROOT / "assets/fonts/instrument-serif-italic.woff2", 46)
    d = ImageDraw.Draw(og)
    d.text((700, 150), "NOMADIC", font=title, fill=(255, 255, 255))
    d.text((700, 290), "RIZ", font=title, fill=(255, 255, 255))
    d.text((704, 450), "Explore deeper.", font=tag, fill=(242, 205, 150))
    d.text((704, 502), "Travel wiser.", font=tag, fill=(242, 205, 150))
except Exception as e:
    print("social image text skipped:", e)
og.info = {}
og.save(OUT / "og-image.jpg", "JPEG", quality=84, optimize=True, progressive=True)
print("done")
