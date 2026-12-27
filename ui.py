"""How the app looks: background, styles, the start screen and the answer view (stage 4, D-044 to D-046)."""

import html
import logging
import re

import streamlit as st

from config import REPORTS
from pages import figure_image, page_image, page_link
from photos import FILE_TYPES, MAX_UPLOAD_MB
from questions import CARDS, COMMON, HEADING, INTRO, surprise

FOOTER = (
    "Includes NASA source material. NASA hasn't reviewed or endorsed this app.  \n"
    "Answers are written by AI and can be wrong, so check the page each one cites.  \n"
    "Questions the app can't answer are saved without names, to help choose what to add next. "
    "Please don't type personal details.  \n"
    "A photo you add is only compared with the reports' figures. It isn't saved or sent to the AI."
)

# Streamlit gives an element with key="x" the class "st-key-x"; the rules below use those names.
CSS = """
<style>
.stApp { background: #04060F url("app/static/galaxy.webp") top right / cover no-repeat fixed; }
.stAppHeader { background: transparent; }
.stMainBlockContainer { max-width: 940px; padding-top: 4.6rem; padding-bottom: 0; }

/* Start screen heading */
.st-key-hero h1 {
  font-size: clamp(2.3rem, 5.2vw, 3.65rem); line-height: 1.06; font-weight: 750; letter-spacing: -0.02em;
  max-width: 11.5em; padding: 0 0 .7rem; text-shadow: 0 2px 22px rgba(4, 6, 15, .85);
}
.st-key-hero p { font-size: 1.1rem; line-height: 1.55; max-width: 30em; text-shadow: 0 1px 12px #04060F, 0 0 3px #04060F; }

/* Mission cards: equal height, question rows with a line above each */
.st-key-cards { margin-top: 1.4rem; }
.st-key-cards [data-testid="stColumn"] > div, .st-key-cards [class*="st-key-card-"] { height: 100%; }
[class*="st-key-card-"] {
  background: rgba(6, 9, 26, .84); border: 1px solid #2A3352; border-radius: 14px; padding: 1.35rem 1.3rem .7rem; gap: 0;
}
[class*="st-key-card-"] h2 { font-size: 1.3rem; font-weight: 650; margin: 0; padding: 0 0 .5rem; }
[class*="st-key-card-"] h2 span { color: #FFD58F; font-weight: 450; margin-left: .3rem; }
[class*="st-key-card-"] .stMarkdown p { color: #B4BCD6; line-height: 1.5; margin: 0; padding-bottom: 1.1rem; }
[class*="st-key-card-"] .stMarkdown [data-testid="stMarkdownContainer"] { margin-bottom: 0; }
[class*="st-key-ask-"] { width: 100%; }
[class*="st-key-ask-"] button {
  width: 100%; min-height: 44px; justify-content: flex-start; text-align: left; padding: .5rem .3rem;
  border: 0; border-top: 1px solid #2A3352; border-radius: 0; background: transparent; color: #EEF1FB;
}
[class*="st-key-ask-"] button > div { justify-content: flex-start; }
[class*="st-key-ask-"] button p { color: inherit; margin: 0; font-size: 1rem; }
[class*="st-key-ask-"] button::before {
  content: ""; flex: none; width: 5px; height: 5px; border-radius: 50%; background: #9DB8FF; margin: 0 .8rem 0 .1rem;
}
[class*="st-key-ask-"] button:hover { background: rgba(157, 184, 255, .10); color: #FFF; }

/* Round buttons */
[class*="st-key-pill-"] button {
  border-radius: 999px; min-height: 44px; padding: .5rem 1.15rem; background: rgba(6, 9, 26, .80); border: 1px solid #2A3352;
}
[class*="st-key-pill-"] button:hover { border-color: #9DB8FF; color: #FFF; }
.stButton button:focus-visible { outline: 2px solid #9DB8FF; outline-offset: 2px; }

/* Answer view: a dark panel, so text never sits on the bright part of the galaxy */
.question { font-size: 1.4rem; line-height: 1.3; font-weight: 700; margin: 1.6rem 0 0; padding: 0; overflow-wrap: anywhere;
  text-shadow: 0 0 14px #04060F, 0 0 5px #04060F, 0 0 2px #04060F; }
.st-key-panel { background: rgba(6, 9, 26, .90); border: 1px solid #2A3352; border-radius: 14px; padding: 1.35rem 1.35rem 1.1rem; }
.waiting { background: rgba(6, 9, 26, .90); border: 1px solid #2A3352; border-radius: 14px; padding: 1.6rem 1.35rem; color: #B4BCD6;
  animation: waiting 1.6s ease-in-out infinite alternate; }
@keyframes waiting { to { color: #EEF1FB; border-color: #9DB8FF; } }
@media (prefers-reduced-motion: reduce) { .waiting { animation: none; } }
.answer { font-size: 1.06rem; line-height: 1.75; margin: 0 0 .3rem; }
.answer sup { color: #FFD58F; font-weight: 700; font-size: .78em; line-height: 0; margin-left: .12em; white-space: nowrap; }
.quote { border-left: 3px solid #FFD58F; margin: .2rem 0 .4rem; padding: .1rem 0 .1rem .9rem; color: #D5DBEE; line-height: 1.6; white-space: pre-line; }
.st-key-panel [data-testid="stExpander"] summary { min-height: 44px; }
/* A tall figure would push the sources off the screen. Its button opens it full size. */
[class*="st-key-figure-"] img { width: auto !important; max-width: 100%; max-height: 26rem; }
.st-key-match img { width: auto !important; max-width: 100%; max-height: 17rem; }
.st-key-explore { gap: 0; margin-top: .6rem; }
.st-key-explore .stMarkdown p { color: #B4BCD6; padding-bottom: .5rem; text-shadow: 0 0 6px #04060F; }

.st-key-footer { margin-top: 1.6rem; }
.st-key-footer p { color: #A3ABC6; font-size: .86rem; line-height: 1.5; }

/* Question box: stays at the bottom of the window. It's placed in the page (question_box) rather than in
   Streamlit's own bottom bar, which scrolls every page to its end on load and hides the heading on a phone. */
[data-testid="stLayoutWrapper"]:has(> .st-key-askbox) { position: sticky; bottom: 0; z-index: 10; margin-top: auto; }
.stMainBlockContainer > [data-testid="stVerticalBlock"] { min-height: calc(100vh - 4.6rem); }
.st-key-askbox { position: relative; padding: 1.2rem 0 1.4rem; }
.st-key-askbox::before { content: ""; position: absolute; inset: 0 auto 0 50%; width: 100vw; transform: translateX(-50%);
  background: linear-gradient(to bottom, rgba(4, 6, 15, 0), rgba(4, 6, 15, .94) 45%); pointer-events: none; }
.stMain { overflow-x: hidden; }
[data-testid="stChatInput"] > div { background: #0B1024; border: 1px solid #46527C; }

/* Streamlit Community Cloud puts its own badges in the bottom right corner, 46 pixels high. On a narrower window
   they'd cover the send button, so the box sits above them (D-069). */
@media (max-width: 1200px) { .st-key-askbox { padding-bottom: 3.6rem; } }

@media (max-width: 640px) {
  .stApp { background: linear-gradient(rgba(4, 6, 15, .58), rgba(4, 6, 15, .58)),
    #04060F url("app/static/galaxy.webp") 66% top / cover no-repeat fixed; }
  .stMainBlockContainer { padding-top: 3.6rem; }
  /* The two pictures stay side by side, so the answer is in view without scrolling. */
  .st-key-match [data-testid="stHorizontalBlock"] { flex-wrap: nowrap; gap: .8rem; }
  .st-key-match [data-testid="stColumn"] { min-width: 0; flex: 1 1 0; }
  .st-key-match img { max-height: 11rem; }
  .stMainBlockContainer > [data-testid="stVerticalBlock"] { min-height: calc(100vh - 3.6rem); }
}
</style>
"""


def apply_style():
    st.html(CSS)


def start_screen(asked):
    """Heading, a card per mission, Surprise me and the question about both. Returns the Question picked, or None."""
    picked = None
    with st.container(key="hero"):
        st.title(HEADING, anchor=False)
        st.markdown(INTRO)
    with st.container(key="cards"):
        for column, card in zip(st.columns(2, gap="medium"), CARDS):
            with column, st.container(key=f"card-{card['mission']}"):
                st.html(f"<h2>{card['name']} <span>{card['year']}</span></h2>")
                st.markdown(card["summary"])
                for n, question in enumerate(card["questions"]):
                    if st.button(question.text, key=f"ask-{card['mission']}-{n}", type="tertiary"):
                        picked = question
    with st.container(key="pills", horizontal=True):
        if st.button("Surprise me", key="pill-surprise"):
            picked = surprise(asked)
        if st.button(COMMON.text, key="pill-common"):
            picked = COMMON
    return picked


def question_box(disabled=False, notice=None):
    """The box for typed questions and photos. Returns (text, photo file) just sent; each can be None."""
    with st.container(key="askbox"):
        if notice:
            st.warning(notice)
        sent = st.chat_input("Ask your own question, or add a photo", disabled=disabled, accept_file=True,
                             file_type=FILE_TYPES, max_upload_size=MAX_UPLOAD_MB)
    if not sent:
        return None, None
    return sent.text.strip() or None, sent.files[0] if sent.files else None


def footer():
    with st.container(key="footer"):
        st.markdown(FOOTER)


START_OVER = "start over"
TRY_AGAIN = "try again"
BUSY_WAITING = "The AI service that writes the answers is busy. Still trying, for up to a minute..."
ROUTE_TEXT = {
    "one": "only the {mission} report, because the question is about that mission",
    "both": "each report separately, because the question is about both missions",
    "all": "both reports together",
}
MISSION_NAMES = {r["id"]: r["mission"] for r in REPORTS}


def answer_panel(question):
    """The question as a heading, and the empty panel its answer goes in."""
    st.html(f'<h1 class="question">{html.escape(question)}</h1>')
    return st.container(key="panel")


def waiting_view(question, photo=False):
    """The whole page while an answer is being written.

    Streamlit leaves the previous page's elements up, still clickable, until a run ends, and a click
    then would stop the answer and start it again. So the panel, follow-ups and buttons of the last
    answer are each replaced here by a single element, and the question box is locked.
    Returns a function that says Gemini is busy, for when the answer takes longer.
    """
    st.html(f'<h1 class="question">{html.escape(question)}</h1>')
    doing = "Looking for your picture in the reports..." if photo else "Searching the reports..."
    panel = st.empty()

    def show(message):
        panel.html(f'<div class="waiting" role="status">{message}</div>')

    show(doing)
    st.empty()
    st.empty()
    footer()
    question_box(disabled=True)
    return lambda: show(BUSY_WAITING)


def answer_html(text):
    """The answer with its [n] markers as raised numbers. The text is escaped first: a model wrote it."""
    marked = re.sub(r"\s*((?:\[\d+\])+)", lambda m: "<sup>" + ", ".join(sorted(re.findall(r"\d+", m.group(1)), key=int)) + "</sup>",
                    html.escape(text))
    return f'<p class="answer">{marked}</p>'


def quote_html(text):
    """A cited passage. One that starts mid-sentence loses its broken first word and opens with an ellipsis."""
    if not re.match(r"[A-Z0-9(\"'\u201c]", text):
        text = "\u2026 " + text.split(" ", 1)[-1]
    return f'<blockquote class="quote">{html.escape(text)}</blockquote>'


def answer_view(question, answer, asked, photo=None):
    """One answered question. Returns the Question picked next, START_OVER, TRY_AGAIN, or None."""
    picked = None
    matched = answer["figure"]
    with answer_panel(question):
        if photo:
            show_match(photo, matched)
        st.html(answer_html(answer["content"]))
        if answer["failed"] and st.button("Try again", key="pill-retry"):
            picked = TRY_AGAIN
        shown = [c for c in answer["citations"] if c.get("figure") and not (photo and c["figure"] == matched["figure"])]
        for c in shown[:MAX_FIGURES]:
            show_figure(c)
        for c in answer["citations"]:
            show_source(c)
        if not answer["failed"]:
            show_workflow(answer["trace"])
    with st.container(key="explore"):
        st.markdown("Keep exploring" if answer["citations"] else "Questions the reports can answer")
        for n, q in enumerate(answer["follow_ups"]):
            if st.button(q.text, key=f"ask-next-{n}", type="tertiary"):
                picked = q
    with st.container(key="pills", horizontal=True):
        if st.button("Surprise me", key="pill-surprise"):
            picked = surprise(asked)
        if st.button("Start over", key="pill-restart"):
            picked = START_OVER
    return picked


MAX_FIGURES = 2  # shown under an answer; the rest are still listed as sources


def show_match(photo, matched):
    """The reader's photo next to the figure it matched, so they can see whether the match is right."""
    with st.container(key="match"):
        left, right = st.columns(2)
        with left:
            st.image(photo, width="stretch", alt="The picture you added")
            st.caption("Your picture")
        if matched:
            with right:
                st.image(figure_image(matched["figure"]), width="stretch", alt=matched["section"])
                st.caption(f"Matched to {matched['section']}. {matched['label']}, page {matched['page']}")


def show_figure(c):
    """A figure the answer cites, with its caption. `section` reads "Figure 4-16: Lithium hydroxide ..."."""
    try:
        with st.container(key=f"figure-{c['n']}"):
            st.image(figure_image(c["figure"]), width="stretch", alt=c["text"])
            st.caption(f"{c['section']}. {c['label']}, page {c['page']}")
    except Exception:
        logging.exception("Couldn't show figure %s", c["figure"])


def show_source(c):
    """One cited source: the passage, a picture of its page, and a link to the report at that page."""
    # The page picture is drawn only once the reader opens the source.
    box = st.expander(f"{c['n']}. {c['label']}, page {c['page']}", key=f"source-{c['id']}-{c['n']}", on_change="rerun")
    if not box.open:
        return
    with box:
        if c.get("section"):
            # Escaped, or "2. MCO mishap" turns into a numbered list.
            st.caption(re.sub(r"^(\d+)\.", r"\1\\.", c["section"]))
        if c.get("figure"):
            st.caption("What the figure shows. This description was written by AI and checked by a person; it isn't "
                       "text from the report.")
        st.html(quote_html(c["text"]))
        st.link_button(f"Open the full report at page {c['page']}", page_link(c["report"], c["page"]))
        try:
            st.image(page_image(c["report"], c["page"]), width="stretch",
                     alt=f"Page {c['page']} of the {c['label']}. The passage quoted above is on it.")
        except Exception:
            st.caption("The picture of this page couldn't be loaded.")


def show_workflow(trace):
    """How one answer was made: the steps that ran, with timings and results."""
    if not trace:
        return
    steps = {t["step"]: t for t in trace}
    lines = []  # (step in bold with its details, optional list)
    if "match" in steps:
        m = steps["match"]
        verdict = "It's a copy of the first one" if m["found"] else "None is close enough, so there's no answer"
        lines.append((f"**Compare your picture with the {m['compared']} pictures of figures from the reports**, {m['seconds']}s. "
                      f"This counts the places where small details line up. {verdict}. The closest:",
                      [f"{c['section']}, {c['label']}, page {c['page']}: {c['places']} places" for c in m["candidates"]]))
    if "embed" in steps:
        e = steps["embed"]
        lines.append((f"**Turn the question into numbers** that capture its meaning: `{e['model']}`, "
                      f"{e['dimensions']} numbers, {e['seconds']}s", None))
    if "retrieve" in steps:
        r = steps["retrieve"]
        where = ROUTE_TEXT[r["route"]].format(mission=MISSION_NAMES.get(r.get("mission"), ""))
        lines.append((f"**Search** {where}: the best matches out of {r['index_size']} short passages, by meaning and "
                      f"by shared words, {r['seconds']}s. A lower distance means a closer match.",
                      [f"{hit['source']}, page {hit['page']}: distance {hit['distance']}, rank {hit.get('meaning_rank')} by meaning, "
                       f"{hit.get('keyword_rank') or 'none'} by shared words" for hit in r["hits"]]))
    if "check" in steps:
        c = steps["check"]
        verdict = "close enough to answer" if c["passed"] else "too far from anything in the reports, so no answer"
        distance = "none" if c["closest_distance"] is None else f"{c['closest_distance']:.3f}"
        lines.append((f"**Check the evidence**: the question is about {c['figure']}, which is in the reports" if c.get("figure") else
                      f"**Check the evidence**: closest distance {distance} (limit {c['max_distance']}), {verdict}", None))
    if "generate" in steps:
        g = steps["generate"]
        lines.append((f"**Write the answer from those passages only**: `{g['model']}`, {g['seconds']}s, "
                      f"{g.get('citations', 0)} source(s) cited", None))
    with st.expander("How this answer was found"):
        for n, (line, items) in enumerate(lines, 1):
            st.markdown(line.replace("**", f"**{n}. ", 1))
            if items:
                st.markdown("\n".join(f"- {item}" for item in items))
        st.caption(f"Total: {sum(t['seconds'] for t in trace):.1f}s")
