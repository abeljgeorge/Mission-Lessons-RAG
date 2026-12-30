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
# "This" is the app only when the reader isn't looking at a figure.
_THIS = re.compile(rf"{_WHAT} this {_ABOUT}")


def asks_about_app(question, figure=None):
    """True if the whole question is about the app. `figure` is the one the reader is asking about, if any."""
    plain = re.sub(r"['\u2019`]", "", question.lower())
    plain = " ".join(re.sub(r"[^\w\s]", " ", plain).split())
    plain = re.sub(r"^(?:(?:hi|hello|hey|so|ok|okay) )+", "", plain)
    return bool(_NAMES_APP.fullmatch(plain) or (not figure and _THIS.fullmatch(plain)))
