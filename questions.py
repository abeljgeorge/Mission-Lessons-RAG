"""Questions the app offers, and the words on the start screen.

Every question here must be one the reports answer (D-010). Each has the mission it's about,
so search looks only in that report ("Could it have been caught before launch?" names neither).
"""

import random
from dataclasses import dataclass


@dataclass(frozen=True)
class Question:
    text: str
    mission: str | None  # "apollo13", "mco", or None for a question about both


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
            Question("Could it have been caught before launch?", "apollo13"),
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
            Question("How close to Mars did it get?", "mco"),
            Question("How did the unit mix-up go unnoticed?", "mco"),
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
    Question("What did the crew say right after the accident?", "apollo13"),
    Question("By what factor was the thruster effect underestimated?", "mco"),
    Question("How many contributing causes did the board list?", "mco"),
    Question("Why did the thrusters fire more often than expected?", "mco"),
    Question("When was the last signal received?", "mco"),
]

ALL = [q for card in CARDS for q in card["questions"]] + [COMMON] + MORE


def surprise(asked):
    """A random question whose text isn't in `asked`; any question once all have been asked."""
    return random.choice([q for q in ALL if q.text not in asked] or ALL)
