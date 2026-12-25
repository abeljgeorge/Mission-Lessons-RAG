"""Crop the reports' figures and have Gemini describe each one, once (stage 5, D-013, D-052).

Usage (from the project root):
    python tools/figures.py crop        # save each figure in data/figures.json as an image in data/figures/
    python tools/figures.py describe    # describe the figures that have no description yet

data/figures.json is the list of figures: where each is, its caption, its description and whether the
description has been reviewed. A described figure is never sent to Gemini again. Only reviewed ones
go in the index. Review them with `streamlit run tools/review_figures.py`.
"""

import json
import os
import sys
import time

import pypdfium2

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import FIGURES_DIR, FIGURES_PATH, GENERATION_MODEL, REPORTS  # noqa: E402

IMAGE_SIZE = 1600  # pixels on the longer side
SECONDS_BETWEEN_CALLS = 4.5  # the free tier allows about 15 requests a minute

PROMPT = """Describe this figure from an official accident investigation report, so that people can find it by searching.

Its caption is: "{caption}"

- "kind": what sort of image it is.
- "description": 2 to 4 plain sentences saying what the figure shows and how its parts are arranged. For a graph, say what each axis measures and what the line does, with the start and end values if they're marked. For a path or sequence, give the marked events in order with their times or distances.
- "labels": every readable label, exactly as printed, one per item. Leave out the caption.

Rules
- Describe only what can be seen in the image or is in the caption. Don't add history, causes or explanations.
- If something is too small or blurred to read, leave it out. Never guess a word or a number.
- If a person is visible, say "a person". Never say or guess who it is.
"""

SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "kind": {"type": "STRING", "enum": ["photo", "diagram", "graph"]},
        "description": {"type": "STRING"},
        "labels": {"type": "ARRAY", "items": {"type": "STRING"}},
    },
    "required": ["kind", "description", "labels"],
    "propertyOrdering": ["kind", "labels", "description"],
}


def load_figures():
    with open(FIGURES_PATH, encoding="utf-8") as f:
        return json.load(f)


def save_figures(figures):
    # Written to a second file first, so a crash can't leave half a file.
    with open(FIGURES_PATH + ".tmp", "w", encoding="utf-8") as f:
        json.dump(figures, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(FIGURES_PATH + ".tmp", FIGURES_PATH)


def image_path(figure):
    return os.path.join(FIGURES_DIR, figure["id"] + ".webp")


def crop():
    os.makedirs(FIGURES_DIR, exist_ok=True)
    pdfs = {r["id"]: pypdfium2.PdfDocument(r["pdf"]) for r in REPORTS}
    for figure in load_figures():
        page = pdfs[figure["report"]][figure["page"] - 1]
        left, top, right, bottom = figure["box"]  # shares of the page's width and height
        width, height = page.get_size()
        scale = IMAGE_SIZE / max((right - left) * width, (bottom - top) * height)
        picture = page.render(scale=scale).to_pil().convert("RGB")
        w, h = picture.size
        picture.crop((round(left * w), round(top * h), round(right * w), round(bottom * h))).save(
            image_path(figure), quality=82, method=6)
    print(f"Saved {len(load_figures())} images to {FIGURES_DIR}")


def describe_image(data, mime_type, caption):
    from google.genai import types

    import rag_system

    response = rag_system._call_with_retry(
        rag_system.get_client().models.generate_content, model=GENERATION_MODEL,
        contents=[types.Part.from_bytes(data=data, mime_type=mime_type), PROMPT.format(caption=caption)],
        config=types.GenerateContentConfig(temperature=0, response_mime_type="application/json", response_schema=SCHEMA),
    )
    return json.loads(response.text)


def describe():
    figures = load_figures()
    todo = [f for f in figures if not f.get("description")]
    print(f"{len(figures) - len(todo)} figures already described, {len(todo)} to do.")
    for n, figure in enumerate(todo):
        with open(image_path(figure), "rb") as f:
            result = describe_image(f.read(), "image/webp", figure["caption"])
        figure.update(kind=result["kind"], description=result["description"], labels=result["labels"],
                      described_by=GENERATION_MODEL, reviewed=False)
        save_figures(figures)  # after each one, so a quota stop loses nothing
        print(f"  {figure['id']}: {len(result['labels'])} labels")
        if n + 1 < len(todo):
            time.sleep(SECONDS_BETWEEN_CALLS)


if __name__ == "__main__":
    steps = {"crop": crop, "describe": describe}
    if len(sys.argv) != 2 or sys.argv[1] not in steps:
        sys.exit(__doc__)
    steps[sys.argv[1]]()
