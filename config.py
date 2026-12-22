"""All settings in one place: models, search, chunking, paths and the reports."""

import os

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(ROOT, "data")

APP_NAME = "Mission Lessons Assistant"

# Gemini models. Quotas are per model, so the fallback has its own.
EMBEDDING_MODEL = "gemini-embedding-001"
GENERATION_MODEL = "gemini-3.8-flash"
FALLBACK_MODEL = "gemini-3.5-flash-lite"
# After the primary hits its daily quota, skip it for this long before trying it again.
PRIMARY_COOLDOWN_SECONDS = 3600

# Index
CHROMA_PATH = os.path.join(ROOT, "chroma_db")
COLLECTION_NAME = "mission_reports"
EMBED_BATCH_SIZE = 20

# Search and chunking
TOP_K = 5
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
    },
]
