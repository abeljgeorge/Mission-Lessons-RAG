"""Answers questions about the app itself, such as "What is this chatbot about?" (D-072).

The reports say nothing about the app, so search finds no evidence and the question would be declined. The
reply is a fixed text: no Gemini request, and nothing in it can be made up. Only whole questions about the app
match. Anything more, such as "What is this report about?", goes to search as usual.
"""

import re

MESSAGE = (
    "This assistant explains why two space missions went wrong: Apollo 13 (1970) and Mars Climate Orbiter (1999). "
    "Its answers come from the official investigation reports, and each one shows the page it came from. "
    "If the reports don't have the answer, it says so. "
    "Type a question, add a photo of a figure from one of the reports, or start with a question below."
)

_WHAT = r"(?:what is|whats|wats|what)"
_APP = r"(?:this|the|your) (?:ai )?(?:chat ?bot|bot|app|assistant|website|site)"
_ABOUT = r"(?:all )?a?bout"
_NAMES_APP = re.compile("|".join([
    rf"{_WHAT} {_APP}(?: {_ABOUT}| for)?",
    rf"what (?:does|can|do) {_APP} do",
    rf"how (?:does|do) {_APP} work",
    rf"(?:tell me|explain) (?:{_ABOUT} )?{_APP}",
    r"what (?:can|do) you do",
    r"what can i ask(?: you)?(?: about)?",
    r"(?:who|what) are you",
]))
# "This" is the app only when the reader isn't asking about a figure. These have to be caught here: "What is this?"
# is just close enough to the figure descriptions to pass the distance check, and got an answer about random figures.
_THIS = re.compile("|".join([
    rf"{_WHAT} this(?: thing| page)?(?: {_ABOUT}| for)?",
    r"(?:what am i|what are we) looking at",
    r"(?:what is|whats) (?:going on|happening) here",
    r"explain this",
    r"how does this work",
    r"how (?:do|can) i use this",
]))
# Words that point at a figure on the screen, unless the question names one itself ("figure 4-17", "page 8").
_POINTS = re.compile(
    r"\b(?:this|that|the) (?:black and white |\w+ )?(?:figure|picture|photo|photograph|image|graph|chart|diagram|drawing|schematic)\b"
    r"|\b(?:on|at|in) the (?:left|right|top|bottom|middle|cent(?:er|re))\b(?! of)"
    r"|\bwhat (?:does|is) (?:it|this|that) show(?:ing)?\b"
)
_NAMES_FIGURE = re.compile(r"\b(?:figure|fig|page) \d")


def asks_about_app(question, figure=None):
    """True if the whole question is about the app. `figure` is the one the reader is asking about, if any."""
    plain = _plain(question)
    return bool(_NAMES_APP.fullmatch(plain) or (not figure and _THIS.fullmatch(plain)))


def points_at_figure(question):
    """True for "What is this?" or "What does the picture show?", asked under an answer that shows a figure (D-073)."""
    plain = _plain(question)
    return bool(_THIS.fullmatch(plain) or (_POINTS.search(plain) and not _NAMES_FIGURE.search(plain)))


def _plain(question):
    plain = re.sub(r"['\u2019`]", "", question.lower())
    plain = " ".join(re.sub(r"[^\w\s]", " ", plain).split())
    return re.sub(r"^(?:(?:hi|hello|hey|so|ok|okay) )+", "", plain)
