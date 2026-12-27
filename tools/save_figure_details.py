"""Save the small details of every figure, so the first photo after a start doesn't wait for them (D-066).

Usage (from the project root), after adding or changing a figure:
    venv/Scripts/python.exe tools/save_figure_details.py

It uses no Gemini requests.
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import photos  # noqa: E402
from config import FIGURE_DETAILS_PATH, FIGURES_PATH  # noqa: E402

if __name__ == "__main__":
    with open(FIGURES_PATH, encoding="utf-8") as f:
        ids = sorted(figure["id"] for figure in json.load(f))
    photos.save_details(ids)
    print(f"Saved {len(ids)} figures to {FIGURE_DETAILS_PATH}, {os.path.getsize(FIGURE_DETAILS_PATH) / 1e6:.1f} MB")
