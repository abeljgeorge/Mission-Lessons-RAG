"""Check search only, without the answer model: route, closest distance, evidence found.

Usage (from the project root):
    venv/Scripts/python.exe eval/check_search.py

Costs one embedding call per question and no answer calls, so it can run while the
answer model's quota is used up. Results go to eval/search_check.json.

Besides the test set, it runs questions the app must decline: off-topic ones, and
near-topic ones the reports don't answer. Their closest distances, next to those of
answerable questions, are what the decline threshold (D-008) is set from.
"""

import json
import os
import sys

EVAL_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(EVAL_DIR)
os.chdir(ROOT)
sys.path.insert(0, ROOT)
sys.path.insert(0, EVAL_DIR)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import questions as app_questions  # noqa: E402
from rag_system import embed_texts, load_collection, retrieve  # noqa: E402
from run_eval import evidence_hits  # noqa: E402

# Must be declined. "off" = nothing to do with the reports; "near" = about the missions,
# but the reports don't say (the model has to decline these; distance alone can't).
DECLINE_SET = [
    ("off", "What is the capital of France?"),
    ("off", "How do I bake sourdough bread?"),
    ("off", "Who won the 2018 football World Cup?"),
    ("off", "Write me a poem about cats."),
    ("off", "What will the weather be tomorrow?"),
    ("off", "Explain how a car engine works."),
    ("off", "What is the stock price of Apple?"),
    ("off", "Translate 'good morning' into Spanish."),
    ("near", "Who directed the movie Apollo 13?"),
    ("near", "When did the Perseverance rover land on Mars?"),
    ("near", "What did the Apollo 13 astronauts eat for breakfast?"),
    ("near", "How much did Mars Climate Orbiter cost?"),
]


def main():
    collection = load_collection()
    questions = json.load(open(os.path.join(EVAL_DIR, "questions.json"), encoding="utf-8"))
    rows = [(q["id"], q["category"], q["question"], q) for q in questions]
    rows += [(f"x{n:02d}", kind, text, None) for n, (kind, text) in enumerate(DECLINE_SET, 1)]

    # Questions the app offers are searched the way the app does it: with their mission and search wording (D-047).
    offered = [app_questions.find(r[2]) for r in rows]
    searched = [o.search if o and o.search else r[2] for o, r in zip(offered, rows)]
    embeddings = embed_texts(searched, task_type="RETRIEVAL_QUERY")
    out = []
    print(f"{'id':5} {'kind':8} {'route':14} {'closest':>7}  evidence  pages")
    for (id_, kind, text, q), o, wording, emb in zip(rows, offered, searched, embeddings):
        mission = (q.get("context_mission") if q else None) or (o.mission if o else None)
        result = retrieve(collection, wording, emb, mission=mission)
        pages = [f"{h['report']}:{h['page']}" for h in result["hits"]]
        hits = evidence_hits(q["evidence"], [h["text"] for h in result["hits"]]) if q and q["evidence"] else {}
        found = ((any if q.get("evidence_any") else all)(hits.values())) if hits else None
        route = result["route"] + (f":{result['mission']}" if result["mission"] else "")
        print(f"{id_:5} {kind:8} {route:14} {result['closest_distance']:7.3f}  {str(found):8}  {', '.join(pages)}")
        out.append({"id": id_, "kind": kind, "question": text, "route": route,
                    "closest_distance": round(result["closest_distance"], 4), "evidence_found": found, "pages": pages})

    with open(os.path.join(EVAL_DIR, "search_check.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)

    answerable = [r["closest_distance"] for r in out if r["kind"] in ("fact", "cross", "premise")]
    off = [r["closest_distance"] for r in out if r["kind"] == "off"]
    print(f"\nAnswerable: closest distance up to {max(answerable):.3f}")
    print(f"Off-topic:  closest distance from {min(off):.3f}")


if __name__ == "__main__":
    main()
