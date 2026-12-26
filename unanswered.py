"""The log of questions the app couldn't answer, used to choose what to add next (D-011, D-049, D-050).

Each entry holds the time (UTC), the question, the mission it seemed to be about and why it was declined.
Nothing about the reader is saved: no name, IP address or session.

Online, entries go to a private Google Sheet, because Streamlit Community Cloud wipes its disk on restart.
Without Sheet settings, or if the Sheet can't be reached, they go to logs/unanswered.jsonl, which git ignores.

The Sheet is written by a small script attached to it, tools/unanswered_sheet.gs. Settings, in
.streamlit/secrets.toml or the app's Secrets on Streamlit Cloud:
    UNANSWERED_LOG_URL = "the script's web app address, ending in /exec"
    UNANSWERED_LOG_SECRET = "the same secret as in the script"

Run `python unanswered.py` to check the connection. It adds the column names if the Sheet is empty.
"""

import json
import logging
import os
import threading
import time
from datetime import datetime, timezone

import httpx
import streamlit as st

from config import REPORTS, ROOT

LOG_PATH = os.path.join(ROOT, "logs", "unanswered.jsonl")
COLUMNS = ["time_utc", "question", "mission", "reason"]
MAX_QUESTION_LENGTH = 500
REASONS = {
    "weak_evidence": "no close match in the reports",
    "not_in_reports": "passages found, but no answer in them",
    "refused": "not a question about the reports",
    "uncited": "answer had no usable citation",
    "no_figure_match": "picture didn't match a figure in the reports",
}
MISSIONS = {r["id"]: r["mission"] for r in REPORTS}

TIMEOUT_SECONDS = 30
RETRY_WAIT_SECONDS = 5

_file_lock = threading.Lock()


def record(question, result):
    """Log a declined question. Never raises and never keeps the reader waiting for the Sheet."""
    try:
        if result.get("status") not in REASONS:
            return
        entry = {
            "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"),
            "question": " ".join(question.split())[:MAX_QUESTION_LENGTH],
            "mission": "both" if result.get("route") == "both" else MISSIONS.get(result.get("mission"), ""),
            "reason": REASONS[result["status"]],
        }
        settings = sheet_settings()  # read here: Streamlit's secrets belong to the page's own thread
        if settings:
            threading.Thread(target=_save_online, args=(entry, *settings), daemon=True).start()
        else:
            _save_local(entry)
    except Exception:
        logging.exception("Couldn't log an unanswered question")


def sheet_settings():
    """(web app address, secret), or None when they aren't set."""
    try:
        url, secret = st.secrets["UNANSWERED_LOG_URL"], st.secrets["UNANSWERED_LOG_SECRET"]
    except (KeyError, FileNotFoundError):  # no secrets file, or the settings aren't in it
        return None
    return (url, secret) if url and secret else None


def _save_local(entry):
    with _file_lock:
        os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def _save_online(entry, url, secret):
    try:
        for attempt in (1, 2):
            try:
                _send(url, secret, row=[entry[c] for c in COLUMNS])
                return
            except Exception:
                if attempt == 2:
                    raise
                time.sleep(RETRY_WAIT_SECONDS)
    except Exception as e:
        # Only the kind of error: the full text can include the script's private address.
        logging.error("Couldn't write to the Google Sheet (%s); saved the question to the local file instead",
                      type(e).__name__)
        _save_local(entry)


def _send(url, secret, row=None):
    """Post to the Sheet's script. Without a row it only checks the connection."""
    # Apps Script runs the request, then redirects to its reply.
    response = httpx.post(url, json={"secret": secret, "row": row}, timeout=TIMEOUT_SECONDS, follow_redirects=True)
    response.raise_for_status()
    # Apps Script answers 200 even when the script fails, so the reply itself has to say it worked.
    try:
        reply = response.json()
    except ValueError:
        raise RuntimeError("Google sent a web page, not the script's reply") from None
    if not reply.get("ok"):
        raise RuntimeError(f"the script answered: {reply.get('error')}")


def main():
    settings = sheet_settings()
    if not settings:
        print("No Sheet settings found, so unanswered questions are saved to", LOG_PATH)
        return
    try:
        _send(*settings)
    except httpx.HTTPStatusError as e:
        problem = f"Google answered {e.response.status_code}"
    except (httpx.HTTPError, httpx.InvalidURL, RuntimeError) as e:
        problem = str(e) if isinstance(e, RuntimeError) else type(e).__name__
    else:
        print("Connected. Unanswered questions will be added to your Google Sheet.")
        return
    print(f"Not connected: {problem}.\nCheck that the address ends in /exec, the secret is the same in both places, "
          "and the script is deployed with access for Anyone.")
    raise SystemExit(1)


if __name__ == "__main__":
    main()
