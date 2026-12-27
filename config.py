"""All settings in one place: models, search, chunking, paths and the reports."""

import os

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(ROOT, "data")
# The list of figures with their descriptions, and the cropped images (tools/figures.py, D-052).
FIGURES_PATH = os.path.join(DATA_DIR, "figures.json")
FIGURES_DIR = os.path.join(DATA_DIR, "figures")
# The small details of each figure that photos are compared with (tools/save_figure_details.py, D-066).
FIGURE_DETAILS_PATH = os.path.join(DATA_DIR, "figure_details.npz")

# Embeddings of the questions the app offers (tools/save_question_embeddings.py, D-061).
QUESTION_EMBEDDINGS_PATH = os.path.join(DATA_DIR, "question_embeddings.npz")

APP_NAME = "Mission Lessons Assistant"

# Gemini models. The app answers with GENERATION_MODEL only. TEST_MODEL is for test runs
# (run_eval.py --test-model): it was overloaded in every try from 23 to 25 December 2026 (D-048).
EMBEDDING_MODEL = "gemini-embedding-001"
GENERATION_MODEL = "gemini-3.5-flash-lite"
TEST_MODEL = "gemini-3.8-flash"
# How much the answer model reasons before it writes. It adds about 2 seconds, and stops it from merging two
# statements that stand side by side in a report (D-060).
ANSWER_THINKING = "MEDIUM"

# Index
CHROMA_PATH = os.path.join(ROOT, "chroma_db")
COLLECTION_NAME = "mission_reports"
EMBED_BATCH_SIZE = 20
# Free tier: 100 embedding requests a minute, and each text in a batch counts as one.
# ingest.py stays under this so a full build doesn't stop halfway.
EMBED_TEXTS_PER_MINUTE = 90

# Search and chunking
TOP_K = 8  # was 5; raised with the keyword weight below (D-037)
FIGURE_MARGIN = 0.03  # a figure this much further than the closest passage is still added (D-054)
# A reader's photo is a copy of a figure if small details line up in this many different places, if this
# share of the details that look alike agree on one viewpoint, and if it has this many times more such
# places than any figure on another page (D-057).
MIN_MATCHING_PLACES = 12
MIN_AGREEING_SHARE = 0.4
MIN_MATCH_LEAD = 1.5
# Weight of the keyword ranking against the meaning ranking (1.0) in fusion (D-037).
KEYWORD_WEIGHT = 0.5
# Each excerpt is sent with this many chunks before and after it, from the same page and section,
# so the answer model reads whole statements (D-042).
NEIGHBOUR_CHUNKS = 1
# Questions about both missions get, from each report, this many excerpts chosen by the question
# plus this many from the report's summary pages (D-031, D-036).
TOP_K_PER_REPORT = 2
SUMMARY_K_PER_REPORT = 2
# Summary passages are ranked by this, not by the question's words: a comparison of two failures
# needs each board's account of what went wrong (D-036).
OVERVIEW_QUERY = "What caused the failure, what went wrong, and why wasn't it caught?"
# Decline without calling the answer model when the closest chunk is further than this (D-008).
# Set from eval/check_search.py: answerable questions <= 0.308, off-topic >= 0.388.
MAX_DISTANCE = 0.35
CHUNK_SIZE = 400
CHUNK_OVERLAP = 80

# The reports. `label` is how answers name the report (never "according to NASA", D-004).
# Page numbers cited in answers are PDF page numbers (D-005).
REPORTS = [
    {
        "id": "mco",
        "mission": "Mars Climate Orbiter",
        "year": 1999,
        "label": "Mars Climate Orbiter report",
        "title": "Mars Climate Orbiter Mishap Investigation Board, Phase I Report",
        "pdf": os.path.join(DATA_DIR, "Mars Orbiter Mishap.pdf"),
        "text": None,
        "url": "https://llis.nasa.gov/llis_lib/pdf/1009464main1_0641-mr.pdf",
        # PDF pages left out of the index: the contents page lists every section title,
        # so it would match many questions without answering any (D-019).
        "skip_pages": [2],
        # Where the report states its overall findings: executive summary and root cause (D-036).
        "summary_pages": [6, 7, 16],
        # (first PDF page, heading text printed on that page, section name). ingest.py
        # checks each heading really is on its page. Taken from the pages themselves:
        # the contents page is one page out for sections 6 to 8 and the appendix.
        "sections": [
            (1, "Mars Climate Orbiter Mishap Investigation Board", "Cover"),
            (3, "Signature Page", "Signature page"),
            (4, "Consultants", "List of consultants"),
            (5, "Acknowledgements", "Acknowledgements"),
            (6, "Executive Summary", "Executive summary"),
            (9, "1. Mars Climate Orbiter (MCO) and Mars Polar", "1. MCO and MPL project descriptions"),
            (13, "2. Mars Climate Orbiter (MCO) Mishap", "2. MCO mishap"),
            (15, "3. Method of Investigation", "3. Method of investigation"),
            (16, "4. Mars Climate Orbiter (MCO) Root Cause", "4. MCO root cause and MPL recommendations"),
            (17, "5. Mars Climate Orbiter (MCO) Contributing Causes", "5. MCO contributing causes and MPL recommendations"),
            (26, "6. Mars Climate Orbiter (MCO) Observations", "6. MCO observations and MPL recommendations"),
            (31, "7. Mars Polar Lander (MPL) Observations", "7. MPL observations and recommendations"),
            (37, "8. Phase II Plan", "8. Phase II plan"),
            (38, "Appendix", "Appendix: letter establishing the board"),
            (48, "Acronym list", "Acronyms"),
        ],
    },
    {
        "id": "apollo13",
        "mission": "Apollo 13",
        "year": 1970,
        "label": "Apollo 13 report",
        "title": "Report of Apollo 13 Review Board",
        "pdf": os.path.join(DATA_DIR, "REPORT OF APOLLO 13 REVIEW BOARD.pdf"),
        # Words come from NASA's plain-text version; pages and figures from the PDF (D-006).
        "text": os.path.join(DATA_DIR, "REPORT OF APOLLO 13 REVIEW BOARD.txt"),
        "url": "https://ntrs.nasa.gov/api/citations/20170000913/downloads/20170000913.pdf",
        # Chapters 4 and 5 only, for now (D-002): text lines 4053 to the end, PDF pages 108-208.
        "text_lines": (4053, None),
        # Chapter 5, part 1: the board's account of what happened and why (D-036).
        "summary_pages": [167, 168, 169],
        "pdf_pages": (108, 208),
        # Lines 6121-6183 repeat lines 6058-6120 word for word (findings 9-11). The PDF has them
        # once (page 180). ingest.py checks the two copies match before dropping the second (D-029).
        "duplicate_lines": [(6121, 6183, 6058)],
        # Errors in the plain text, each checked against the PDF page image (D-029).
        # (wrong text, right text, PDF page, why). Each must match exactly once.
        "errata": [
            ("I9. Finding", "19. Finding", 185, "letter I for digit 1"),
            ("7 Findings", "7. Findings", 178, "missing full stop after the finding number"),
            ("less than 0.lg vibration", "less than 0.1g vibration", 185, "letter l for digit 1"),
            ("7.5mm Hg to 0.lmm Hg", "7.5mm Hg to 0.1mm Hg", 200, "letter l for digit 1"),
            ("\n1. The recorded internal tank temperature", "\nl. The recorded internal tank temperature",
             176, "list item l (after k) read as digit 1"),
            ("current at 80° + 10° F", "current at 80° ± 10° F", 175, "plus-minus sign read as plus"),
        ],
        # Hyphenated words split at a line end that the unwrap rule would otherwise join (D-029).
        "hyphenated_words": ["nautical-mile", "teflon-coated", "out-of"],
    },
]
