"""How the app looks: background, styles and the start screen (stage 4, D-044)."""

import streamlit as st

from questions import CARDS, COMMON, HEADING, INTRO, surprise

FOOTER = (
    "Includes NASA source material. NASA hasn't reviewed or endorsed this app.  \n"
    "Answers are written by AI and can be wrong, so check the page each one cites."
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

/* Answers: a dark panel, so text never sits on the bright part of the galaxy */
.stChatMessage { background: rgba(6, 9, 26, .90); border: 1px solid #2A3352; }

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

@media (max-width: 640px) {
  .stApp { background: linear-gradient(rgba(4, 6, 15, .58), rgba(4, 6, 15, .58)),
    #04060F url("app/static/galaxy.webp") 66% top / cover no-repeat fixed; }
  .stMainBlockContainer { padding-top: 3.6rem; }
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


def question_box():
    """The box for typed questions. Returns the text just sent, or None."""
    with st.container(key="askbox"):
        return st.chat_input("Ask your own question")


def footer():
    with st.container(key="footer"):
        st.markdown(FOOTER)
