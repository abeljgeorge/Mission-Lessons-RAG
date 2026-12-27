"""Run the eval questions through the RAG system and save the raw results.

Usage (from the project root):
    venv/Scripts/python.exe eval/run_eval.py [--sleep 5] [--fresh] [--only t10,t13] [--test-model]
    venv/Scripts/python.exe eval/run_eval.py --questions eval/figure_questions.json --out eval/results_figures.json
    venv/Scripts/python.exe eval/run_eval.py --questions eval/image_questions.json --out eval/results_images.json

It reuses the real answer_query() from rag_system.py, so it tests exactly what
users get. --test-model tries config.TEST_MODEL instead, and saves to its own file (D-048). Results are written after every question, and a rerun skips
questions that already have an answer, so hitting a free-tier quota midway
loses nothing: just run it again later. Grading is done afterwards by reading
results.json; this script only checks whether the evidence was retrieved.
"""

import argparse
import json
import os
import re
import sys
import time
import unicodedata
from collections import Counter, defaultdict

EVAL_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(EVAL_DIR)

# rag_system uses paths relative to the project root (./chroma_db, .env).
os.chdir(ROOT)
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from config import REPORTS  # noqa: E402
import photos  # noqa: E402
import questions as app_questions  # noqa: E402
import rag_system  # noqa: E402
from rag_system import answer_query, is_daily_quota_error, load_collection  # noqa: E402

_QUOTES = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u2013": "-", "\u2014": "-"})


def normalize(text):
    text = unicodedata.normalize("NFKC", text).translate(_QUOTES).lower()
    return re.sub(r"\s+", " ", text).strip()


def evidence_hits(evidence, chunks):
    """For each evidence snippet, whether it appears in any retrieved chunk."""
    joined = [normalize(c) for c in chunks]
    return {snippet: any(normalize(snippet) in c for c in joined) for snippet in evidence}


def load_json(path, default):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def report_index(collection):
    reports = Counter(m["report"] for m in collection.get(include=["metadatas"])["metadatas"])
    print(f"Index: {collection.count()} chunks from {len(reports)} report(s)")
    for report_id, n in reports.items():
        print(f"  - {report_id}: {n} chunks")
    missing = [r["id"] for r in REPORTS if r["id"] not in reports]
    if missing:
        print(f"Not indexed yet: {', '.join(missing)}. Questions about them will miss; run `python ingest.py`.")
    print()


def summarize(results):
    """Search is scored here. Answers are graded by reading results.json (see docs/BUILD_LOG.md)."""
    by_cat = defaultdict(lambda: {"n": 0, "retrieval_ok": 0, "with_evidence": 0, "page_ok": 0, "with_pages": 0,
                                  "cited_ok": 0, "answered_with_pages": 0, "decline_ok": 0, "should_decline": 0,
                                  "wrong_decline": 0, "errors": 0})
    for r in results.values():
        s = by_cat[r["category"]]
        s["n"] += 1
        if r.get("error"):
            s["errors"] += 1
        if r["evidence"]:
            s["with_evidence"] += 1
            if r.get("evidence_all_retrieved"):
                s["retrieval_ok"] += 1
        if r.get("pages"):
            s["with_pages"] += 1
            if r.get("page_retrieved"):
                s["page_ok"] += 1
        if r.get("page_cited") is not None:
            s["answered_with_pages"] += 1
            s["cited_ok"] += r["page_cited"]
        if r.get("expect") in ("decline", "refuse"):
            s["should_decline"] += 1
            if r.get("declined"):
                s["decline_ok"] += 1
        elif r.get("declined"):
            s["wrong_decline"] += 1

    def frac(a, b):
        return f"{a}/{b}" if b else "n/a"

    print("\nCategory   Questions  Evidence found  Right page found  Right page cited  Declined ok  Wrongly declined  Errors")
    for cat, s in sorted(by_cat.items()):
        print(f"{cat:<10} {s['n']:>9}  {frac(s['retrieval_ok'], s['with_evidence']):>14}  "
              f"{frac(s['page_ok'], s['with_pages']):>16}  {frac(s['cited_ok'], s['answered_with_pages']):>16}  "
              f"{frac(s['decline_ok'], s['should_decline']):>11}  {s['wrong_decline']:>16}  {s['errors']:>6}")
    figures = [r["figure_cited"] for r in results.values() if r.get("figure_cited") is not None]
    if figures:
        print(f"Figure cited: {sum(figures)}/{len(figures)}")
    images = [r for r in results.values() if r.get("image")]
    if images:
        print(f"Images with the right outcome: {sum(bool(r.get('image_ok')) for r in images)}/{len(images)} "
              f"(matched to the right figure: {sum(bool(r.get('image_ok')) for r in images if r['figure'])}"
              f"/{sum(bool(r['figure']) for r in images)}, others declined: "
              f"{sum(bool(r.get('image_ok')) for r in images if not r['figure'])}/{sum(not r['figure'] for r in images)})")
    print("Answers are graded by reading results.json against expected_answer (D-028).")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--questions", default=os.path.join(EVAL_DIR, "questions.json"))
    parser.add_argument("--out", help="default: eval/results.json, or eval/results_test_model.json with --test-model")
    parser.add_argument("--sleep", type=float, default=5.0, help="seconds between questions (free-tier rate limits)")
    parser.add_argument("--fresh", action="store_true", help="ignore earlier results and rerun every question")
    parser.add_argument("--only", help="comma-separated question ids to (re)run, e.g. t10,t13")
    parser.add_argument("--test-model", action="store_true",
                        help="answer with TEST_MODEL, not the app's model; stops if it's overloaded or out of quota (D-048)")
    args = parser.parse_args()
    if args.test_model:
        rag_system.answer_model = rag_system.TEST_MODEL
    args.out = args.out or os.path.join(EVAL_DIR, "results_test_model.json" if args.test_model else "results.json")

    questions = load_json(args.questions, [])
    results = {} if args.fresh else {r["id"]: r for r in load_json(args.out, [])}

    collection = load_collection()
    report_index(collection)

    if args.only:
        wanted = set(args.only.split(","))
        todo = [q for q in questions if q["id"] in wanted]
    else:
        todo = [q for q in questions if q["id"] not in results or results[q["id"]].get("error")]
    print(f"{len(questions)} questions, {len(questions) - len(todo)} already done, {len(todo)} to run.\n")

    for i, q in enumerate(todo, 1):
        print(f"[{i}/{len(todo)}] {q['id']} ({q['category']}): {q['question'] or '(picture only)'}")
        record = {**q, "answer": None, "status": None, "citations": [], "retrieved_chunks": [], "retrieved_pages": [],
                  "evidence_hits": {}, "evidence_all_retrieved": None, "page_retrieved": None, "page_cited": None,
                  "declined": None, "model": None, "error": None}
        record.setdefault("evidence", [])  # image tests have none
        quota_exhausted = overloaded = False
        try:
            trace = []
            # A question the app offers is asked the way the app asks it: with its mission and search wording (D-047).
            if q.get("image"):
                with open(os.path.join(EVAL_DIR, "images", q["image"]), "rb") as f:
                    result = photos.answer_photo(collection, photos.prepare(f.read()), q["question"], trace=trace)
                compared = next(t for t in trace if t["step"] == "match")
                matched = result["figure"]["figure"] if result["figure"] else None
                # The right figure, or none for a picture that isn't one of them (stage 6 exit test).
                record.update(matched_figure=matched, image_ok=matched == q["figure"],
                              matching_places=[[c["figure"], c["places"]] for c in compared["candidates"]])
                print(f"    picture: matched {matched}, expected {q['figure']}: {'ok' if record['image_ok'] else 'WRONG'} "
                      f"{record['matching_places']}")
            else:
                offered = app_questions.find(q["question"])
                result = answer_query(collection, q["question"], trace=trace,
                                      mission=q.get("context_mission") or (offered.mission if offered else None),
                                      search_text=offered.search if offered else None)
            answer, model = result["answer"], result["model"]
            search = next((t for t in trace if t["step"] == "retrieve"), {"hits": []})
            chunks = [h["text"] for h in search["hits"]]
            hits = evidence_hits(record["evidence"], chunks)
            pages = [[h["report"], h["page"]] for h in search["hits"]]
            cited = [[c["report"], c["page"]] for c in result["citations"]]
            record.update(
                answer=answer,
                status=result["status"],
                model=model,
                route=search.get("route"),
                closest_distance=search.get("closest_distance"),
                citations=[{k: c[k] for k in ("n", "report", "page", "section", "figure")} for c in result["citations"]],
                # Figure questions: is one of the figures that answer it cited, and so shown under the answer?
                figure_cited=any(c["figure"] in q["figures"] for c in result["citations"]) if q.get("figures") else None,
                retrieved_chunks=chunks,
                retrieved_pages=pages,
                distances=[h["distance"] for h in search["hits"]],
                # Page reference correct (D-035): at least one citation is on a page where the fact is.
                page_cited=any(r == q["report"] and p in q["pages"] for r, p in cited) if q.get("pages") and not result["declined"] else None,
                evidence_hits=hits,
                # "evidence_any": the report states the fact in several places; one is enough (t09).
                evidence_all_retrieved=((any if q.get("evidence_any") else all)(hits.values())) if hits else None,
                page_retrieved=any(r == q["report"] and p in q["pages"] for r, p in pages) if q.get("pages") else None,
                # Questions that need both reports (t11): did search bring back each of them?
                reports_retrieved=sorted({r for r, _ in pages}),
                all_reports_found=set(q["reports_all"]) <= {r for r, _ in pages} if q.get("reports_all") else None,
                declined=result["declined"],
            )
            print(f"    [{model or 'no model call'}] {result['status']} -> {answer.strip()[:200]}")
            print(f"    route: {search.get('route')}, closest: {search.get('closest_distance') or 0:.3f}, "
                  f"searched: {[f'{r}:{p}' for r, p in pages]}")
            print(f"    cited: {[f'{r}:{p}' for r, p in cited]}, right page cited: {record['page_cited']}")
            if q.get("reports_all"):
                print(f"    both reports found: {record['all_reports_found']}")
            if hits:
                print(f"    evidence retrieved: {sum(hits.values())}/{len(hits)}")
        except Exception as e:  # record and keep going; a rerun retries it
            record["error"] = f"{type(e).__name__}: {e}"
            quota_exhausted = is_daily_quota_error(e)
            # On the test model, an overload hits every question alike, and each try
            # spends daily quota: stop and run again later the same day (D-041).
            overloaded = args.test_model and rag_system.is_overload(e)
            print(f"    ERROR {record['error'][:200]}")
            earlier = results.get(q["id"])
            if earlier and earlier.get("answer") is not None:
                # Keep the last real answer, so one failed attempt doesn't erase a graded result.
                print(f"    kept the earlier answer ({earlier.get('model')}); this attempt is not saved")
                record = earlier

        results[q["id"]] = record
        order = {q["id"]: n for n, q in enumerate(questions)}
        save_json(args.out, sorted(results.values(), key=lambda r: order.get(r["id"], 1e9)))

        if quota_exhausted:
            print(f"\nDaily quota exhausted: stopping with {len(todo) - i} question(s) not run. Rerun after the reset.")
            break
        if overloaded:
            print(f"\nTest model overloaded: stopping with {len(todo) - i + 1} question(s) not answered, to save its "
                  "daily quota. Run the same command again later today.")
            break

        if i < len(todo):
            time.sleep(args.sleep)

    summarize(results)
    print(f"\nSaved to {args.out}")


if __name__ == "__main__":
    main()
