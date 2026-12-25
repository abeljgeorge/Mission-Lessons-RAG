"""Does a question about each figure bring that figure back? Search only, no answer model (stage 5 exit test).

    venv/Scripts/python.exe eval/check_figures.py

Each question in eval/figure_questions.json lists the figures that answer it. Some figures take two
pages or show the same thing, so one of those listed is enough.
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rag_system import embed_texts, load_collection, retrieve  # noqa: E402


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "figure_questions.json"), encoding="utf-8") as f:
        questions = json.load(f)
    collection = load_collection()
    embeddings = embed_texts([q["question"] for q in questions], task_type="RETRIEVAL_QUERY")
    found = 0
    for q, embedding in zip(questions, embeddings):
        hits = retrieve(collection, q["question"], embedding)["hits"]
        place = next((n for n, h in enumerate(hits, 1) if h["figure"] in q["figures"]), None)
        found += place is not None
        print(f"{q['id']} {'found, place ' + str(place) if place else 'MISSED':15} {q['question']}  "
              f"[figures found: {', '.join(h['figure'] for h in hits if h['figure']) or 'none'}]")
    print(f"\n{found} of {len(questions)} figure questions bring back their figure.")


if __name__ == "__main__":
    main()
