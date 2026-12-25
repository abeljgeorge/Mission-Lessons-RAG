"""Check the figure descriptions by hand (stage 5, D-013). Only approved ones go in the index.

    streamlit run tools/review_figures.py

Compare each description with the picture, correct it if needed, and approve it. Every change is
saved to data/figures.json at once, so you can stop and carry on later.
"""

import os
import sys

import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figures import image_path, load_figures, save_figures  # noqa: E402

st.set_page_config(page_title="Figure review", layout="wide")
figures = load_figures()
ids = [f["id"] for f in figures]
st.session_state.setdefault("at", next((n for n, f in enumerate(figures) if not f.get("reviewed")), 0))


def go(n):
    st.session_state.at = n % len(figures)


def name(f):
    number = f"Figure {f['number']}" if f.get("number") else "Unnumbered photo"
    return f"{number}, page {f['page']}"


def save(approved):
    """Save this figure's text. Approving moves on to the next one that isn't approved."""
    fresh = load_figures()
    f = fresh[at]
    f["description"] = " ".join(st.session_state[f"text-{f['id']}"].split())
    f["labels"] = [line.strip() for line in st.session_state[f"labels-{f['id']}"].splitlines() if line.strip()]
    f["reviewed"] = approved
    save_figures(fresh)
    if approved:
        left = [n for n in [*range(at + 1, len(fresh)), *range(at)] if not fresh[n].get("reviewed")]
        if left:
            go(left[0])


at = st.session_state.at
figure = figures[at]
done = sum(bool(f.get("reviewed")) for f in figures)

st.progress(done / len(figures), text=f"{done} of {len(figures)} approved")
left, right = st.columns([3, 2], gap="large")
with left:
    st.image(image_path(figure), width="stretch")
with right:
    mission = "Apollo 13" if figure["report"] == "apollo13" else "Mars Climate Orbiter"
    st.subheader(f"{mission}: {name(figure)}")
    st.markdown(f"**Caption in the report:** {figure['caption']}")
    if figure.get("note"):
        st.caption(figure["note"])
    if figure.get("check"):
        st.info(figure["check"])
    st.text_area("Description. Is every statement true of the picture?", figure.get("description", ""), height=220,
                 key=f"text-{figure['id']}")
    st.text_area("Labels, one per line, as printed", "\n".join(figure.get("labels", [])), height=220,
                 key=f"labels-{figure['id']}")
    if figure.get("reviewed"):
        st.success("Approved")
    with st.container(horizontal=True):
        st.button("Approve", type="primary", on_click=save, args=(True,), disabled=not figure.get("description"))
        st.button("Save without approving", on_click=save, args=(False,))
        st.button("Back", on_click=go, args=(at - 1,))
        st.button("Next", on_click=go, args=(at + 1,))
