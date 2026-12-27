"""Questions about a photo or screenshot of a figure (stage 6, D-056, D-057).

The photo is compared with every figure in the index by its small details: corners, line ends, letters. If
it's a copy of a figure, many of them line up the same way, whatever the angle, crop or blur. That is done on
this computer, so the photo isn't sent anywhere or saved. The answer is then written from the figure's own
checked description and the report. The answer model never sees the photo.
"""

import hashlib
import io
import logging
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageOps

import rag_system
from config import FIGURE_DETAILS_PATH, MIN_AGREEING_SHARE, MIN_MATCH_LEAD, MIN_MATCHING_PLACES
from pages import figure_image

DEFAULT_QUESTION = "What does this figure show?"  # for a photo sent without a question
NO_MATCH_MESSAGE = ("I couldn't find that picture in the reports. I know the figures in the Mars Climate Orbiter report, "
                    "the figures in chapters 4 and 5 of the Apollo 13 report, and its two photos of the service module. "
                    "If yours is one of those, try a sharper photo that shows the whole figure.")

FILE_TYPES = ["jpg", "jpeg", "png", "webp"]
MAX_UPLOAD_MB = 10
MAX_SIDE = 1600  # pixels: enough for the screen
MAX_PIXELS = 60_000_000  # refuses a small file that unpacks to an enormous picture

COMPARE_SIDE = 1000  # pixels: photos and figures are compared at this size
MAX_DETAILS = 3000  # per picture
CLOSER_THAN_NEXT = 0.75  # a detail counts only if its best partner is this much closer than the second best
MAX_OFFSET = 5  # pixels a detail may be from where the overall fit puts it
PLACE_SIZE = 12  # pixels: details this close together count as one place


class UnreadablePhotoError(ValueError):
    """The upload isn't a picture this app can open."""


def prepare(data):
    """The upload as a plain JPEG: turned upright, at most MAX_SIDE, and without its metadata."""
    try:
        picture = Image.open(io.BytesIO(data))
        if picture.width * picture.height > MAX_PIXELS:
            raise UnreadablePhotoError("the picture is too large")
        # Made smaller first: a 48-megapixel phone photo takes 200 MB at full size (D-062).
        picture.draft("RGB", (MAX_SIDE, MAX_SIDE))  # JPEG only: opens it at a half, a quarter or an eighth
        if picture.mode not in ("L", "RGB", "RGBA"):
            picture = picture.convert("RGBA")
        picture.thumbnail((MAX_SIDE, MAX_SIDE))
        picture = ImageOps.exif_transpose(picture).convert("RGBA")
    except UnreadablePhotoError:
        raise
    except Exception as e:  # Pillow raises many kinds for a broken or unknown file
        raise UnreadablePhotoError(str(e)) from e
    # A transparent diagram would turn black without a white page behind it.
    page = Image.new("RGB", picture.size, "white")
    page.paste(picture, mask=picture.getchannel("A"))
    out = io.BytesIO()
    page.save(out, "JPEG", quality=88)
    return out.getvalue()


def details(picture):
    """The picture's distinctive points: (positions, what each looks like, picture size)."""
    grey = np.asarray(picture.convert("L"))
    k = COMPARE_SIDE / max(grey.shape)
    grey = cv2.resize(grey, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    points, looks = cv2.SIFT_create(nfeatures=MAX_DETAILS).detectAndCompute(grey, None)
    return np.float32([p.pt for p in points]).reshape(-1, 2), looks, grey.shape


# Finding a picture's details briefly takes about 200 MB, so it's done for one picture at a time: the host
# guarantees 690 MB (D-062).
_one_at_a_time = threading.Lock()


@lru_cache(maxsize=1)
def figure_details(figure_ids):
    """{figure id: details} for a tuple of figures, once per process.

    They come from the saved file (D-066). A figure that isn't in it, or has changed since, is worked out
    here instead, which takes about 0.2 seconds each.
    """
    saved, found = saved_details(), {}
    for figure_id in figure_ids:
        found[figure_id] = saved.get(figure_id)
        if found[figure_id] is None:
            logging.warning("No saved details for %s; run python tools/save_figure_details.py", figure_id)
            with Image.open(figure_image(figure_id)) as picture:
                found[figure_id] = details(picture)
    return found


def fingerprint(figure_id):
    """Changes when the figure's picture, or the way its details are found, changes."""
    with open(figure_image(figure_id), "rb") as f:
        return hashlib.sha256(f.read() + f"{COMPARE_SIDE} {MAX_DETAILS}".encode()).hexdigest()


def save_details(figure_ids):
    """Write every figure's details to the file. What a detail looks like is 128 whole numbers from 0 to 255."""
    arrays = {}
    for figure_id in figure_ids:
        with Image.open(figure_image(figure_id)) as picture:
            points, looks, size = details(picture)
        arrays.update({f"{figure_id}/points": points, f"{figure_id}/looks": looks.astype(np.uint8),
                       f"{figure_id}/size": np.array(size), f"{figure_id}/fingerprint": np.array(fingerprint(figure_id))})
    np.savez_compressed(FIGURE_DETAILS_PATH, **arrays)


def saved_details():
    """{figure id: details} from the file, leaving out figures that have changed. Empty without a usable file."""
    if not os.path.exists(FIGURE_DETAILS_PATH):
        return {}
    try:
        with np.load(FIGURE_DETAILS_PATH, allow_pickle=False) as f:
            ids = [name.removesuffix("/fingerprint") for name in f.files if name.endswith("/fingerprint")]
            return {i: (f[f"{i}/points"], f[f"{i}/looks"].astype(np.float32), tuple(f[f"{i}/size"].tolist()))
                    for i in ids if os.path.exists(figure_image(i)) and str(f[f"{i}/fingerprint"]) == fingerprint(i)}
    except Exception:  # a damaged file only costs time
        logging.exception("Couldn't read %s", FIGURE_DETAILS_PATH)
        return {}


def matching_places(photo, figure):
    """In how many different places the photo's details line up with the figure's, or 0 if by chance.

    Places are counted, not details, because one letter or line end can give several details. In a chance
    fit most of the look-alike details disagree with it; in a real one most agree (D-057).
    """
    (photo_points, photo_looks, size), (figure_points, figure_looks, _) = photo, figure
    if photo_looks is None or figure_looks is None or len(photo_looks) < 8 or len(figure_looks) < 8:
        return 0
    pairs = {}  # each detail of the figure can be used once, by its closest partner
    for best, second in cv2.BFMatcher().knnMatch(photo_looks, figure_looks, k=2):
        if best.distance < CLOSER_THAN_NEXT * second.distance:
            if best.trainIdx not in pairs or best.distance < pairs[best.trainIdx].distance:
                pairs[best.trainIdx] = best
    if len(pairs) < 8:
        return 0
    source = photo_points[[p.queryIdx for p in pairs.values()]]
    target = figure_points[[p.trainIdx for p in pairs.values()]]
    # The one change of viewpoint that explains the most pairs.
    fit, agree = cv2.findHomography(source, target, cv2.USAC_MAGSAC, MAX_OFFSET, maxIters=5000, confidence=0.999)
    if fit is None or not _possible(fit, size):
        return 0
    agree = agree.ravel() > 0
    if agree.mean() < MIN_AGREEING_SHARE:
        return 0
    return min(len({tuple(place) for place in (points[agree] // PLACE_SIZE).tolist()}) for points in (source, target))


def _possible(fit, size):
    """Could a camera have seen the figure this way? A chance fit usually folds, mirrors or crushes the picture."""
    h, w = size
    corners = cv2.perspectiveTransform(np.float32([[[0, 0], [w, 0], [w, h], [0, h]]]), fit)[0]
    if not cv2.isContourConvex(corners) or cv2.contourArea(corners, oriented=True) <= 0:
        return False
    return 0.02 < cv2.contourArea(corners) / (w * h) < 50


def rank_figures(figure_ids, photo):
    """[(matching places, figure id)], best first."""
    with _one_at_a_time:
        mine = details(Image.open(io.BytesIO(photo)))
        figures = figure_details(tuple(sorted(figure_ids)))
        with ThreadPoolExecutor(4) as pool:
            scores = list(pool.map(lambda f: matching_places(mine, figures[f]), figures))
    return sorted(((n, f) for n, f in zip(scores, figures)), reverse=True)


def is_match(ranked, page_of):
    """Details line up in enough places, and in clearly more than in any figure on another page (D-057).

    Two figures on one page can both be in the photo. Either is right then, and the page cited is the same.
    """
    best, figure = ranked[0]
    others = [n for n, f in ranked[1:] if page_of[f] != page_of[figure]]
    return best >= MIN_MATCHING_PLACES and best >= MIN_MATCH_LEAD * max(others, default=0)


def match(collection, photo, trace=None):
    """The figure a prepared photo shows {"figure", "report", "page", "section", "label"}, or None."""
    started = time.perf_counter()
    stored = collection.get(where={"kind": "figure"}, include=["metadatas"])["metadatas"]
    figures = {m["figure"]: {"figure": m["figure"], "report": m["report"], "page": m["pdf_page"],
                             "section": m["section"], "label": m["source"].strip()} for m in stored}
    ranked = rank_figures(figures, photo)
    found = figures[ranked[0][1]] if is_match(ranked, {f: (x["report"], x["page"]) for f, x in figures.items()}) else None
    rag_system._trace(trace, "match", started, compared=len(figures), found=found is not None,
                      candidates=[{**figures[f], "places": n} for n, f in ranked[:3]])
    return found


def answer_photo(collection, photo, question=None, trace=None, on_wait=None):
    """Answer a question about a prepared photo. Returns what answer_query returns, plus:
      status  "no_figure_match" when the photo isn't one of the figures
      figure  the matched figure, as match() gives it, or None
    """
    figure = match(collection, photo, trace)
    if not figure:
        return {"answer": NO_MATCH_MESSAGE, "status": "no_figure_match", "declined": True, "citations": [],
                "model": None, "route": "all", "mission": None, "figure": None}
    result = rag_system.answer_query(collection, question or DEFAULT_QUESTION, trace=trace,
                                     mission=figure["report"], figure=figure["figure"], on_wait=on_wait)
    return {**result, "figure": figure}
