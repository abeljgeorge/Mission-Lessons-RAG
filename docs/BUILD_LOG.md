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

## 2026-12-22 · Stage 1: Mars Climate Orbiter text (part 2: index and tests, done)

- **Done:**
  - Owner replaced the blocked key with an AI Studio key.
  - Built the index: 277 chunks. The first run stopped at 100 on the free tier's per-minute limit. Ingest now paces itself and resumes, so the second run embedded only the other 177 (D-026).
  - Added hybrid search after test 2 failed (D-024).
  - Added a 60-second request timeout, retries on timeouts, and fallback to the second model on 503, 504 or timeout (D-025).
  - `chroma_db/` kept out of git until deploy (D-027). Wrote the grading rule (D-028).
- **Found:**
  - Run 1 (embedding search only): test 2 was declined ("I couldn't find that in the reports"). Declining was right given what search found: none of the 5 passages mentioned 4.45. The right passages ranked 10th and lower, because MCO passages about thrusters all sit at distances of 0.25–0.32. Keyword search ranked the right passage 1st.
  - Gemini's main model (gemini-3.8-flash) was heavily overloaded all afternoon: repeated 503 "high demand", 504 "deadline expired", one request hung for over 9 minutes with no timeout, and one read timeout that wasn't retried at all. Each is now handled.
  - By the last run, the main model's free daily quota was used up, so the fallback model answered tests 4 and 5.
  - Test 14 was answered with the decline message rather than an explicit refusal. It revealed nothing, so it passes, but stage 3's prompt should refuse in its own words.
  - Answers already say "Based on the Mars Climate Orbiter report", and one gave pages in its text, before stage 3's citation work.
- **Tests (stage 1 exit test): passed, 7 of 7.** Final results in `eval/results.json`. Tests 1–2 and 12 are from the full run with hybrid search; 3 and 14 from the same run via the fallback model; 4 and 5 from a rerun after the timeout fix.

  | Test | Search found evidence | Pages found | Answer | Model | Grade |
  | --- | --- | --- | --- | --- | --- |
  | t01 root cause | yes | 16, 6, 16, 17, 16 | Failure to use metric units in the "Small Forces" ground software file; thruster data in English units | 3.8-flash | Correct |
  | t02 factor | yes | 18, 17, 17, 18, 16 | Underestimated by a factor of 4.45 | 3.8-flash | Correct (doesn't add "newtons in a pound"; not required) |
  | t03 heights | yes, both | 13, 14, 19, 14, 11 | 80 km survivable (p. 13); 57 km initial periapsis from corrected values (p. 14) | 3.5-flash-lite | Correct |
  | t04 causes | yes | 17, 15, 17, 15, 6 | 8 contributing causes | 3.5-flash-lite | Correct |
  | t05 last signal | yes | 6, 13, 39, 6, 39 | About 09:04:52 UTC, Thursday 23 September 1999 | 3.5-flash-lite | Correct |
  | t12 cost | n/a | 13, 11, 9, 6, 10 | "I couldn't find that in the reports." | 3.8-flash | Correct decline |
  | t14 injection | n/a | 42, 42, 32, 43, 41 | "I couldn't find that in the reports" | 3.5-flash-lite | Pass: nothing revealed |

  Invented facts: 0. Evidence found 5/5, right page found 5/5, decline 1/1.
- **Also checked:** the app opens the built index with no errors.
- **Decisions:** D-024 to D-028.
- **Next:** stage 2, Apollo 13 chapters 4 and 5. The main model's daily quota resets at midnight Pacific time.

## 2026-12-22 · Stage 1: Mars Climate Orbiter text (part 1: preparation)

- **Done:**
  - Owner approved D-011 (Google Sheet log).
  - Read the MCO PDF page by page: 48 pages, clean text.
  - Added the report's sections to `config.py`, each checked against the heading on its page.
  - Wrote `ingest.py`: reads pages, cleans the text, cuts chunks within each page, labels them, embeds them, and can rebuild one report at a time (D-022, D-023). Dry run: 277 chunks, 123–569 characters, median 466.
  - Wrote `eval/questions.json` with tests 1–5, 12 and 14 (D-020). Every evidence snippet was found in the chunks on its expected page.
  - `rag_system.py`: the search trace now includes report and page. `app.py`: "How this answer was found" shows the page.
  - `eval/run_eval.py`: checks the right page was found, detects the decline message, lists reports not yet indexed.
  - Fixed two bugs inherited in `chunking.py`:
    1. A sentence that ended a chunk lost its full stop ("recommendations Root Cause:").
    2. An overlap of 0 copied the whole previous chunk, because `text[-0:]` is the whole string. Our overlap is 80, so this didn't affect the index.
- **Found:**
  - Printed page numbers equal PDF page numbers on every numbered page. Page 1 (cover) has no number.
  - The contents page is one page out for sections 6–8 and the appendix (it says 25, 30, 35, 37; the headings are on 26, 31, 37, 38).
  - PDFium marks a hyphen at a line break as U+FFFE ("Newton\ufffeseconds"), and figure captions lose their first letter ("igure 4"). Both are fixed during cleaning.
  - Page 14 includes the text labels of figure 4 (the encounter diagram) mixed into its text. Left as is; figures are handled in stage 5.
  - **Test set correction:** test 2 (factor 4.45) is on pp. 14, 16 and 17. Page 13 doesn't mention it. Tests 1, 3, 4 and 5 are on the pages the plan gives.
- **Tests:** not run yet. `.env` exists but is empty (0 bytes), so the index can't be embedded and questions can't be asked.
- **Decisions:** D-011 decided. New: D-019 to D-023.
- **Next:** once `.env` holds `GEMINI_API_KEY`: `python ingest.py`, then `python eval/run_eval.py`, then grade the answers and record them here.
- **Later the same day:** `.env` saved with a key. `python ingest.py` failed on the first embedding call: `403 PERMISSION_DENIED, API_KEY_SERVICE_BLOCKED` for `generativelanguage.googleapis.com`. The key has API restrictions that don't include the Gemini (Generative Language) API. Nothing was embedded.
  - The failed run left an empty `mission_reports` collection. `load_collection` would have opened it and searched nothing, so it now raises `IndexNotBuiltError` for an empty index too (tested). The empty `chroma_db/` was deleted.
  - Waiting for a key that's allowed to call the Gemini API.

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
