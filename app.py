# Must run before anything imports sqlite3 (ChromaDB does). Linux hosts such as
# Streamlit Community Cloud ship an SQLite too old for ChromaDB; pysqlite3-binary
# bundles a newer one. It has no Windows build, so locally the system sqlite3 is used.
try:
    __import__("pysqlite3")
    import sys

    sys.modules["sqlite3"] = sys.modules.pop("pysqlite3")
except ImportError:
    pass

import logging
import os

import streamlit as st

import ui
from config import APP_NAME, REPORTS
from rag_system import IndexNotBuiltError, answer_query, get_client, is_daily_quota_error, load_collection

st.set_page_config(page_title=APP_NAME, page_icon="🚀")
ui.apply_style()


def resolve_api_key():
    """Use GEMINI_API_KEY from the environment (.env locally), else from Streamlit secrets."""
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        try:
            key = st.secrets["GEMINI_API_KEY"]
        except Exception:  # no secrets file, or the key isn't in it
            key = None
    if key:
        os.environ["GEMINI_API_KEY"] = key
    return key


@st.cache_resource(show_spinner="Loading the document index...")
def load_resources():
    """Open the pre-built ChromaDB index and the Gemini client once per server process.

    Never builds the index: run `python ingest.py` first, so ./chroma_db exists.
    """
    collection = load_collection()
    get_client()
    return collection


if not resolve_api_key():
    st.error("GEMINI_API_KEY is not set. Add it to .env locally, or to the app's Secrets on Streamlit Cloud.")
    st.stop()

try:
    collection = load_resources()
except IndexNotBuiltError:
    st.info("The report index hasn't been built yet. Run `python ingest.py`, then reload this page.")
    st.stop()
except Exception:
    logging.exception("Failed to load the index")
    st.error("Couldn't open the report index. Rebuild it with `python ingest.py`.")
    st.stop()


ROUTE_TEXT = {
    "one": "only the {mission} report, because the question is about that mission",
    "both": "each report separately, because the question is about both missions",
    "all": "both reports together",
}
MISSION_NAMES = {r["id"]: r["mission"] for r in REPORTS}


def show_sources(citations):
    """One expander per cited source, numbered as in the answer. The full galaxy layout comes in stage 4."""
    for c in citations:
        with st.expander(f"{c['n']}. {c['label']}, page {c['page']}"):
            if c.get("section"):
                st.caption(c["section"])
            st.text(c["text"])


def show_workflow(trace):
    """Show how one answer was made: the steps answer_query ran, with timings and results."""
    if not trace:
        return
    steps = {t["step"]: t for t in trace}
    total = sum(t["seconds"] for t in trace)
    with st.expander(f"How this answer was found ({total:.1f}s)"):
        if "embed" in steps:
            e = steps["embed"]
            st.markdown(f"**1. Embed the question**: `{e['model']}`, {e['dimensions']} numbers, {e['seconds']}s")
        if "retrieve" in steps:
            r = steps["retrieve"]
            where = ROUTE_TEXT[r["route"]].format(mission=MISSION_NAMES.get(r.get("mission"), ""))
            st.markdown(
                f"**2. Search** {where}: the {r['top_k']} best of {r['index_size']} chunks by meaning and "
                f"keywords combined, {r['seconds']}s (distance: lower = closer in meaning)"
            )
            for n, hit in enumerate(r["hits"], 1):
                page = f", page {hit['page']}" if hit.get("page") else ""
                ranks = f"meaning rank {hit.get('meaning_rank')}, keyword rank {hit.get('keyword_rank') or '-'}"
                st.markdown(f"{n}. *{hit['source']}{page}*, distance {hit['distance']} ({ranks})")
                st.text(hit["text"])
        if "check" in steps:
            c = steps["check"]
            verdict = "close enough to answer" if c["passed"] else "too far from anything in the reports, so no answer"
            st.markdown(f"**3. Check the evidence**: closest distance {c['closest_distance']:.3f} "
                        f"(limit {c['max_distance']}), {verdict}")
        if "generate" in steps:
            g = steps["generate"]
            note = " (fallback model: the main one is busy or out of quota)" if g["fallback"] else ""
            st.markdown(f"**4. Write the answer from those chunks**: `{g['model']}`{note}, {g['seconds']}s, "
                        f"result: {g['status']}, {g.get('citations', 0)} source(s) cited")


def answer(text, mission=None):
    """Run one question and return the assistant message to store and show."""
    trace, citations = [], []
    with st.spinner("Searching the reports..."):
        try:
            result = answer_query(collection, text, trace=trace, mission=mission)
            content, citations = result["answer"], result["citations"]
        except Exception as e:
            logging.exception("answer_query failed")
            if is_daily_quota_error(e):
                content = "The assistant has reached its daily question limit. Please try again tomorrow."
            else:
                content = "Sorry, something went wrong while answering. Please try again in a moment."
    return {"role": "assistant", "content": content, "citations": citations, "trace": trace}


def ask(text, mission=None):
    """Queue a question and redraw, so the start screen is gone while the answer is being written."""
    st.session_state.messages.append({"role": "user", "content": text})
    st.session_state.pending = (text, mission)
    st.rerun()


if "messages" not in st.session_state:
    st.session_state.messages = []

if not st.session_state.messages:
    asked = st.session_state.setdefault("asked", set())
    picked = ui.start_screen(asked)
    ui.footer()
    typed = ui.question_box()
    if picked:
        asked.add(picked.text)
        ask(picked.text, picked.mission)
    if typed:
        ask(typed)
    st.stop()

# The answer view from the mockup comes next in stage 4; until then, answers show as a chat.
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        show_sources(message.get("citations", []))
        show_workflow(message.get("trace"))

if pending := st.session_state.pop("pending", None):
    with st.chat_message("assistant"):
        st.session_state.messages.append(answer(*pending))
    st.rerun()

if st.button("Start over", key="pill-restart"):
    st.session_state.messages = []
    st.rerun()
ui.footer()
if typed := ui.question_box():
    ask(typed)
