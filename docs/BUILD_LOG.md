# Build log

One entry per work session, newest first. Each entry says what was done, what was found, test results, and which decisions were made (link to [DECISIONS.md](DECISIONS.md)).

Template:

```
## YYYY-MM-DD · Stage n
- Done:
- Found:
- Tests:
- Decisions: D-0xx
- Next:
```

---

## 2026-12-22 · Stage 0: foundations (done)

- **Done:**
  - Owner approved D-008, D-009 and D-010, and settled D-005 (cite PDF pages) and D-006 (plain text for Apollo 13 words). I proposed D-011 (Google Sheet log).
  - Installed pypdfium2 5.16.0 and added it to `requirements.txt`.
  - Added `config.py` with all settings and the report list (D-016).
  - `rag_system.py`: settings come from `config.py`. Removed `build_index()` and the Google Drive loader import. Collection renamed `drive_docs` → `mission_reports`. New `IndexNotBuiltError`. Prompt rewritten for the reports: decline wording "I couldn't find that in the reports", no "according to NASA", no judging people or safety advice. The citation rules come in stage 3.
  - `app.py`: renamed to Mission Lessons Assistant, added the NASA footer line (D-004), a clear message when the index isn't built, input box "Ask your own question". Layout unchanged until stage 4 (D-018).
  - `eval/run_eval.py`: opens the index instead of building it, checks the report count against `config.REPORTS`, venv path fixed.
  - Added `README.md`, `CLAUDE.md`, and `logs/` to `.gitignore`.
  - First commit.
- **Found:**
  - MCO PDF: 48 pages, clean text. PDF page 16 is printed page 16.
  - Apollo 13 PDF: 208 pages. The text layer has scan errors ("CONDVCT", "MlSSlON"), which supports D-006.
  - Apollo 13 plain text has errors too ("Thomas 0. Paine" with a zero), so test numbers still get checked against page images.
  - Opening a missing index made ChromaDB create an empty `chroma_db/` folder. Fixed by checking the folder first (D-017).
- **Tests (stage 0 exit test):** passed.
  - App run with Streamlit's test runner: no exceptions, title "Mission Lessons Assistant", footer line shown, message "The report index hasn't been built yet. Run `python ingest.py`, then reload this page." No `chroma_db/` folder created.
  - No old app name, "drive" or "policy" left in any `.py` file.
  - All `.py` files compile.
- **Decisions:** D-005, D-006, D-008, D-009, D-010 decided. D-011 proposed. New: D-016, D-017, D-018.
- **Needed before stage 1:** a `.env` file with `GEMINI_API_KEY` (not present yet).
- **Next:** stage 1, Mars Climate Orbiter text.

## 2026-12-22 · Before stage 0

- **Done:** set up the virtual environment and installed `requirements.txt`. Checked that `streamlit` and `chromadb` import. Selected `venv` as the VS Code interpreter. Wrote the build plan, decision log and this log. Copied the product plan into `docs/`.
- **Found:**
  - The code is a copy of RAG Policy Assistant. It loads from Google Drive (`drive_loader.py` isn't in this repo), uses the old prompt, and its prompt forbids citations.
  - No PDF library is installed.
  - `data/` has the MCO PDF, the Apollo 13 PDF and the Apollo 13 plain text (7,766 lines).
  - The repo has no commits yet.
- **Tests:** none yet.
- **Decisions:** D-001 to D-015 recorded. D-008, D-009 and D-010 are proposed and need confirming. D-005, D-006 and D-011 are open.
- **Next:** stage 0.
