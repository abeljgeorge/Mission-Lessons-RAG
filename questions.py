"""Questions the app offers, and the words on the start screen.

Every question here must be one the reports answer (D-010). Each has the mission it's about,
so search looks only in that report ("Could it have been caught before launch?" names neither).

A question in everyday words can miss the passage that answers it: the report says "periapsis", not
"how close". Such a question carries `search`, the same question in the report's terms (D-047). Only
search uses it. The reader and the answer model see `text`, and `search` never states the answer.
"""

import math
import random
from dataclasses import dataclass


@dataclass(frozen=True)
class Question:
    text: str
    mission: str | None  # "apollo13", "mco", or None for a question about both
    search: str | None = None  # what to search for, when `text` alone misses the evidence


HEADING = "Two space missions went wrong. Ask why."
INTRO = "Pick a question or type your own. Every answer comes from the official investigation reports, with the page it came from."

# The start-screen cards, in order.
CARDS = [
    {
        "mission": "apollo13",
        "name": "Apollo 13",
        "year": 1970,
        "summary": "An oxygen tank failed on the way to the Moon. The crew came home in the lunar lander.",
        "questions": [
            Question("What went wrong on Apollo 13?", "apollo13"),
            Question(
                "Could it have been caught before launch?", "apollo13",
                search="Preflight tests and detanking at KSC: what could have been detected about the oxygen tank "
                       "no. 2 heater switches, and the decision to fly the tank",
            ),
            Question("How did the crew keep the air safe to breathe?", "apollo13"),
            Question("How did the lunar lander become a lifeboat?", "apollo13"),
        ],
    },
    {
        "mission": "mco",
        "name": "Mars Climate Orbiter",
        "year": 1999,
        "summary": "A mix-up between two units of measurement sent a spacecraft too close to Mars.",
        "questions": [
            Question("Why was Mars Climate Orbiter lost?", "mco"),
            Question(
                "How close to Mars did it get?", "mco",
                search="After the fact navigation estimates of the initial periapsis (lowest point of orbit), "
                       "and the minimum periapse altitude considered survivable",
            ),
            Question(
                "How did the unit mix-up go unnoticed?", "mco",
                search="How the use of English instead of metric units in the ground software went undetected by the "
                       "project's processes, the navigation team and software verification",
            ),
            Question("Did anyone notice it was off course?", "mco"),
        ],
    },
]

COMMON = Question("What did the two failures have in common?", None)

# More questions for Surprise me, each passing in the test set (eval/questions.json).
MORE = [
    Question("What voltage were the Apollo 13 tank switches rated for, and what was applied?", "apollo13"),
    Question("How hot did the heater tube probably get?", "apollo13"),
    Question("What most likely started the fire in the oxygen tank?", "apollo13"),
    Question(
        "What did the crew say right after the accident?", "apollo13",
        search="Crew reports a problem and a main bus B undervoltage in the first minute after the oxygen tank failed",
    ),
    Question("By what factor was the thruster effect underestimated?", "mco"),
    Question("How many contributing causes did the board list?", "mco"),
    Question("Why did the thrusters fire more often than expected?", "mco"),
    Question("When was the last signal received?", "mco"),
]

ALL = [q for card in CARDS for q in card["questions"]] + [COMMON] + MORE


def find(text):
    """The offered question with this text, however it was typed, or None."""
    def plain(t):
        return " ".join(t.lower().split()).rstrip("?. ")
    return next((q for q in ALL if plain(q.text) == plain(text)), None)


def surprise(asked):
    """A random question not in `asked` (a set of question texts); any question once all have been asked."""
    return random.choice([q for q in ALL if q.text not in asked] or ALL)


def starters(asked):
    """One question per mission, not asked yet if possible, and the one about both: for the reply about the app (D-072)."""
    return [next((q for q in card["questions"] if q.text not in asked), card["questions"][0]) for card in CARDS] + [COMMON]


def follow_ups(current, asked, vectors=None, embedding=None, mission=None, k=3):
    """The k questions to offer after an answer: the closest in meaning not asked yet (D-010).

    Questions about the same mission, or about both, come first: "Could it have been caught before
    launch?" under a Mars Climate Orbiter answer would read as being about the orbiter (D-051).
    `mission` is the one the answer was about, or None. `vectors` holds one embedding per question in
    ALL, in the same order; `embedding` is the current question's. An offered question uses its own
    mission and vector instead, because its search wording can be close to something else. Without
    vectors, the list's own order is used. Asked questions fill in only when fewer than k are left,
    and the current question is never offered.
    """
    here = next((i for i, q in enumerate(ALL) if q.text == current), None)
    if here is not None:
        mission = ALL[here].mission
        embedding = vectors[here] if vectors else None
    order = list(range(len(ALL)))
    if vectors and embedding:
        order.sort(key=lambda i: -sum(a * b for a, b in zip(vectors[i], embedding)) / math.hypot(*vectors[i]))
    ranked = [ALL[i] for i in order if i != here]
    # Sorting keeps the order by meaning within each group.
    ranked.sort(key=lambda q: (q.text in asked, bool(mission) and q.mission not in (mission, None)))
    return ranked[:k]
