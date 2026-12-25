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

import questions
import ui
import unanswered
from config import APP_NAME
from rag_system import (
    IndexNotBuiltError,
    answer_query,
    embed_texts,
    get_client,
    is_daily_quota_error,
    load_collection,
)
from search import route_question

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


@st.cache_data(show_spinner=False)
def offered_vectors():
    """Embeddings of the questions the app offers, made once per server process."""
    return embed_texts([q.text for q in questions.ALL], task_type="RETRIEVAL_QUERY")


def answer(text, mission=None, search_text=None):
    """Run one question. Returns what the answer view shows."""
    trace, result = [], {}
    try:
        result = answer_query(collection, text, trace=trace, mission=mission, search_text=search_text)
        content = result["answer"]
        unanswered.record(text, result)
    except Exception as e:
        logging.exception("answer_query failed")
        if is_daily_quota_error(e):
            content = "The assistant has reached its daily question limit. Please try again tomorrow."
        else:
            content = "Sorry, something went wrong while answering. Please try again in a moment."
    try:
        vectors = offered_vectors() if result else None
    except Exception:
        logging.exception("Couldn't embed the offered questions; follow-ups use the list order")
        vectors = None
    follow = questions.follow_ups(text, st.session_state.asked, vectors, result.get("query_embedding"),
                                  mission=result.get("mission"))
    return {"content": content, "citations": result.get("citations", []), "trace": trace,
            "mission": result.get("mission"), "follow_ups": follow}


def ask(text, mission=None):
    """Show a question's page and redraw; the answer is written there.

    A typed question that matches one the app offers is treated as that one.
    """
    offered = questions.find(text)
    if offered:
        text, mission = offered.text, offered.mission
    st.session_state.asked.add(text)
    st.session_state.current = {"question": text, "mission": mission, "answer": None,
                                "search": offered.search if offered else None}
    st.rerun()


def mission_in_context(text):
    """For a typed question that names neither mission, the one the current answer is about (D-032)."""
    current = st.session_state.current
    if not current or not current["answer"] or route_question(text)[0] != "all":
        return None
    return current["answer"]["mission"]


# asked: questions asked this session, so Surprise me and the follow-ups offer new ones.
# current: the question on screen, or None for the start screen.
st.session_state.setdefault("asked", set())
st.session_state.setdefault("current", None)
current = st.session_state.current

if current is None:
    picked = ui.start_screen(st.session_state.asked)
elif current["answer"] is None:
    ui.waiting_view(current["question"])
    current["answer"] = answer(current["question"], current["mission"], current["search"])
    st.rerun()
else:
    picked = ui.answer_view(current["question"], current["answer"], st.session_state.asked)
ui.footer()
typed = ui.question_box()

if picked == ui.START_OVER:
    st.session_state.current = None
    st.rerun()
elif picked:
    ask(picked.text, picked.mission)
elif typed and typed.strip():
    ask(typed.strip(), mission_in_context(typed))
