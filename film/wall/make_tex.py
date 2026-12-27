"""The film's pictures: the oak sheet, the tape's blade, the photos in the frames. Run once; the results are in tex/.
python3 make_tex.py <folder with the walnut scans> <hero photo.jpg>"""
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "tex")
MW = os.path.join(HERE, "..", "..", "src", "static", "mw")


def oak(src):
    """The home film's rift-cut scan, its figure kept, its colour turned to pale white oak."""
    im = cv2.imread(os.path.join(src, "nb3_walnut_quarter_01.jpg"), cv2.IMREAD_GRAYSCALE)
    im = cv2.resize(im, (2400, 1029), interpolation=cv2.INTER_AREA).astype(np.float32)
    small = cv2.resize(im, (300, 128), interpolation=cv2.INTER_AREA)
    soft = cv2.resize(cv2.GaussianBlur(small, (0, 0), 14), (2400, 1029), interpolation=cv2.INTER_CUBIC)
    k = np.clip((im / soft - 1.0) * 1.5 + 0.55, 0, 1)[..., None]
    dark, light = np.float32((72, 116, 152)), np.float32((130, 178, 211))         # blue, green, red
    cv2.imwrite(os.path.join(OUT, "oak.jpg"), (dark + (light - dark) * k).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])


def tape(px=12, inches=25, wide=19.0):
    """A yellow blade: sixteenths, eighths, quarters, halves, inches; every inch has its number, a foot is red."""
    w, h = round(inches * 25.4 * px), round(wide * px)
    im = Image.new("RGB", (w, h), (246, 196, 36))
    d = ImageDraw.Draw(im)
    big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", round(8.6 * px))
    for i in range(inches * 16 + 1):
        x = i / 16 * 25.4 * px
        L = 19.0 if i % 16 == 0 else 7.2 if i % 8 == 0 else 5.4 if i % 4 == 0 else 3.8 if i % 2 == 0 else 2.6
        t = 2.6 if i % 16 == 0 else 2.0
        d.rectangle((x - t, 0, x + t, L * px), fill=(18, 18, 18))
    for n in range(1, inches):
        d.text((n * 25.4 * px - 1.3 * px, h * 0.67), str(n), font=big, fill=(190, 24, 20) if n % 12 == 0 else (18, 18, 18), anchor="rm")
    im.save(os.path.join(OUT, "tape.png"))


def photos(hero):
    for i in range(1, 11):
        Image.open(os.path.join(MW, f"p{i}.webp")).convert("RGB").save(os.path.join(OUT, f"p{i}.jpg"), quality=95)
    im = ImageOps.exif_transpose(Image.open(hero)).convert("RGB")
    w, h = im.size                                          # the large upright frame's print, 16 x 20: a golden retriever, as on the page
    ch = round(w * 0.94 / 0.8)
    x, y, cw = round(w * 0.03), round(h * 0.10), round(w * 0.94)
    im.crop((x, y, x + cw, y + ch)).resize((1760, 2200), Image.LANCZOS).save(os.path.join(OUT, "hero.jpg"), quality=90)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    oak(sys.argv[1])
    tape()
    photos(sys.argv[2])
