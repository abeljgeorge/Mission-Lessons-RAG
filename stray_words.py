"""Finds words that don't belong in an answer (D-064).

Now and then the answer model drops an unrelated word into a good sentence: "destroyed in Regents atmosphere",
"its path around crystalline phases". Answers come only from the reports, so nearly every word in one is also in
the reports, in the question or in data/everyday_words.txt. A word in none of them is a sign of such a slip, and
rag_system asks for the answer again.
"""

import os
import re
from functools import lru_cache

from config import DATA_DIR
from search import STOP_WORDS

EVERYDAY_WORDS_PATH = os.path.join(DATA_DIR, "everyday_words.txt")
WORD = re.compile(r"[^\W\d_]+")
ENDINGS = ("ingly", "edly", "ing", "ies", "ied", "ion", "ed", "es", "er", "ly", "al", "s", "d", "e", "y")


def words(text):
    # Three letters or fewer are mostly units and short forms, and too short to compare by their stem. A word in
    # another script, past Latin and Greek, counts at any length.
    return [w for w in WORD.findall(text.lower()) if len(w) > 3 or max(w) > "\u03ff"]


@lru_cache(maxsize=20000)
def stems(word):
    """The word itself and what's left without a common ending: "stopped" gives stopped, stopp, stop."""
    found = {word}
    for ending in ENDINGS:
        stem = word[: -len(ending)]
        if word.endswith(ending) and len(stem) >= 3:
            found.add(stem)
            if len(stem) > 3 and stem[-1] == stem[-2]:
                found.add(stem[:-1])
    return frozenset(found)


@lru_cache(maxsize=1)
def everyday_words():
    with open(EVERYDAY_WORDS_PATH, encoding="utf-8") as f:
        text = " ".join(line for line in f if not line.startswith("#"))
    return known_stems(words(text)) | STOP_WORDS


def known_stems(vocabulary):
    return frozenset(s for w in vocabulary if w.isalpha() for s in stems(w))


def find(answer, report_stems, question=""):
    """The answer's words that are in neither the reports, the question nor the everyday words."""
    known = known_stems(words(question))
    return [w for w in dict.fromkeys(words(answer))
            if not any(stems(w) & group for group in (report_stems, everyday_words(), known))]
