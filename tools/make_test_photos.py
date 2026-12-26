"""Make photo-like copies of report pages for the image tests (stage 6, D-058).

    python tools/make_test_photos.py

Reads eval/image_questions.json and draws each test that has a `make` entry into eval/images/. The copies are
made by code, not with a camera: a page is tilted onto a desk, lit unevenly, cropped or blurred. The same entry
always gives the same picture. Tests without `make` are downloaded photos (eval/images/SOURCES.md).
"""

import json
import os
import sys

import numpy as np
import pypdfium2
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from config import REPORTS  # noqa: E402

QUESTIONS = os.path.join(ROOT, "eval", "image_questions.json")
IMAGES = os.path.join(ROOT, "eval", "images")


def render(report, page, box=(0, 0, 1, 1), width=1100):
    """Part of a PDF page. `box` is left, top, right, bottom as shares of the page."""
    pdf = pypdfium2.PdfDocument(next(r["pdf"] for r in REPORTS if r["id"] == report))
    sheet = pdf[page - 1]
    scale = width / ((box[2] - box[0]) * sheet.get_width())
    picture = sheet.render(scale=scale).to_pil().convert("RGB")
    w, h = picture.size
    return picture.crop((round(box[0] * w), round(box[1] * h), round(box[2] * w), round(box[3] * h)))


def tilt(picture, rng, amount=0.16):
    """The picture lying on a desk, seen from one side, with uneven light and a little noise."""
    w, h = picture.size
    W, H = round(w * 1.25), round(h * 1.2)
    x0, y0 = (W - w) / 2, (H - h) / 2
    corners = np.array([(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)])
    corners += rng.uniform(-amount, amount, (4, 2)) * [w, h] * [0.6, 0.5]
    # Solve for the perspective that takes each point of the result back to the page.
    rows, targets = [], []
    for (x, y), (u, v) in zip(corners, [(0, 0), (w, 0), (w, h), (0, h)]):
        rows += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        targets += [u, v]
    coefficients = np.linalg.solve(np.array(rows), np.array(targets))
    kwargs = {"size": (W, H), "method": Image.Transform.PERSPECTIVE, "data": tuple(coefficients)}
    page = picture.transform(**kwargs, resample=Image.Resampling.BICUBIC)
    mask = Image.new("L", picture.size, 255).transform(**kwargs)
    desk = np.array([104, 78, 56]) + rng.normal(0, 5, (H, 1, 1)) + rng.normal(0, 3, (H, W, 1))
    out = Image.fromarray(np.clip(desk, 0, 255).astype("uint8"))
    out.paste(page, mask=mask)
    yy, xx = np.mgrid[0:H, 0:W]
    a = rng.uniform(0, 2 * np.pi)
    light = 0.86 + 0.24 * ((xx / W - 0.5) * np.cos(a) + (yy / H - 0.5) * np.sin(a))
    lit = np.asarray(out) * light[..., None] * [1.0, 0.97, 0.9] + rng.normal(0, 5, (H, W, 1))
    return Image.fromarray(np.clip(lit, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(0.8))


def draw_graph():
    """A made-up graph in the style of figures 4-17 to 4-19: it isn't in either report."""
    picture = Image.new("RGB", (1100, 860), "white")
    draw, font = ImageDraw.Draw(picture), ImageFont.load_default(26)
    draw.rectangle((150, 60, 1040, 700), outline="black", width=3)
    points = [(150, 120), (290, 170), (420, 290), (560, 340), (700, 450), (860, 520), (1000, 640)]
    draw.line(points, fill="black", width=4)
    for x, y in points:
        draw.ellipse((x - 7, y - 7, x + 7, y + 7), fill="black")
    for n in range(6):
        draw.text((85, 685 - n * 125), str(n * 20), fill="black", font=font)
        draw.text((140 + n * 170, 712), str(n * 2), fill="black", font=font)
    draw.text((20, 20), "Battery, percent", fill="black", font=font)
    draw.text((500, 755), "Time, hours", fill="black", font=font)
    draw.text((300, 810), "Laptop battery remaining during a workday", fill="black", font=font)
    return picture


def make(spec):
    rng = np.random.default_rng(spec.get("seed", 0))
    if spec.get("graph"):
        picture = draw_graph()
    else:
        picture = render(spec["report"], spec["page"], spec.get("box", (0, 0, 1, 1)), spec.get("width", 1100))
    if spec.get("tilt"):
        picture = tilt(picture, rng, spec["tilt"])
    if spec.get("blur"):
        picture = picture.filter(ImageFilter.GaussianBlur(spec["blur"]))
    return picture


def main():
    os.makedirs(IMAGES, exist_ok=True)
    with open(QUESTIONS, encoding="utf-8") as f:
        tests = [t for t in json.load(f) if t.get("make")]
    for t in tests:
        make(t["make"]).save(os.path.join(IMAGES, t["image"]), quality=80)
    print(f"Made {len(tests)} pictures in {IMAGES}")


if __name__ == "__main__":
    main()
