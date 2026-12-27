"""Ask chosen test questions several times, because some mistakes come and go (stage 7, D-060).

    venv/Scripts/python.exe eval/repeat.py t07,f05,i12 [--times 5] [--out eval/repeat.json]

Questions come from all three test sets and are asked the way the app asks them. A question is embedded and
searched as usual, but only once, so repeats don't use up the free embedding requests. The answers are graded
by reading them. Calls are spaced for the free tier (about 15 answers a minute).
"""

import argparse
import json
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

EVAL_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(EVAL_DIR)
os.chdir(ROOT)
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import photos  # noqa: E402
import questions as app_questions  # noqa: E402
import rag_system  # noqa: E402

SECONDS_BETWEEN_CALLS = 4.3
_lock = threading.Lock()
_next = [0.0]
_embeddings = {}
_embed, _generate = rag_system.embed_texts, rag_system._generate


def embed_once(texts, task_type, patience=None):
    with _lock:
        for t in texts:
            if (t, task_type) not in _embeddings:
                _embeddings[t, task_type] = _embed([t], task_type)[0]
        return [_embeddings[t, task_type] for t in texts]


def generate_in_turn(contents, *args, **kwargs):
    with _lock:
        start = max(_next[0], time.time())
        _next[0] = start + SECONDS_BETWEEN_CALLS
    time.sleep(max(0, start - time.time()))
    return _generate(contents, *args, **kwargs)


def ask(collection, q):
    if q.get("image"):
        with open(os.path.join(EVAL_DIR, "images", q["image"]), "rb") as f:
            result = photos.answer_photo(collection, photos.prepare(f.read()), q["question"])
    else:
        offered = app_questions.find(q["question"])
        result = rag_system.answer_query(collection, q["question"],
                                         mission=q.get("context_mission") or (offered.mission if offered else None),
                                         search_text=offered.search if offered else None)
    return {"status": result["status"], "answer": result["answer"],
            "cited": [[c["n"], c["report"], c["page"], c["figure"]] for c in result["citations"]]}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("ids")
    parser.add_argument("--times", type=int, default=5)
    parser.add_argument("--out", default=os.path.join(EVAL_DIR, "repeat.json"))
    args = parser.parse_args()
    tests = {}
    for name in ("questions.json", "figure_questions.json", "image_questions.json"):
        with open(os.path.join(EVAL_DIR, name), encoding="utf-8") as f:
            tests.update({q["id"]: q for q in json.load(f)})
    rag_system.embed_texts, rag_system._generate = embed_once, generate_in_turn
    collection = rag_system.load_collection()
    ids = args.ids.split(",")
    with ThreadPoolExecutor(3) as pool:
        jobs = {i: [pool.submit(ask, collection, tests[i]) for _ in range(args.times)] for i in ids}
        out = {}
        for i, runs in jobs.items():
            q = tests[i]
            print(f"\n== {i}: {q['question'] or '(picture only)'}\n   expected: {q['expected_answer']}", flush=True)
            out[i] = {"question": q["question"], "expected_answer": q["expected_answer"], "runs": []}
            for run in runs:
                try:
                    r = run.result()
                except Exception as e:  # one failed call shouldn't lose the others
                    r = {"status": "error", "answer": f"{type(e).__name__}: {e}"[:200], "cited": []}
                out[i]["runs"].append(r)
                print(f" - [{r['status']}] {r['answer']}  {[(c[2], c[3]) if c[3] else c[2] for c in r['cited']]}", flush=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
