"""Pictures of report pages, and links that open the report at a page (stage 4, D-046)."""

import threading

import pypdfium2
import streamlit as st

from config import REPORTS

REPORT = {r["id"]: r for r in REPORTS}
PAGE_WIDTH = 1100  # pixels: sharp enough to read at the width of the answer panel
_lock = threading.Lock()  # pdfium can't be used from two threads at once


@st.cache_data(show_spinner=False, max_entries=80)
def page_image(report_id, page):
    """One page of a report as an image. `page` is the PDF page number that answers cite (D-005)."""
    with _lock:
        pdf = pypdfium2.PdfDocument(REPORT[report_id]["pdf"])
        try:
            sheet = pdf[page - 1]
            return sheet.render(scale=PAGE_WIDTH / sheet.get_width()).to_pil().convert("RGB")
        finally:
            pdf.close()


def page_link(report_id, page):
    """The full report online. Browsers' PDF viewers open it at the page after #page=."""
    return f"{REPORT[report_id]['url']}#page={page}"
