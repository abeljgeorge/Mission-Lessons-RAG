# Mission Lessons Assistant: build plan

This plan turns the [product plan](product-plan.md) into stages. Each stage has a goal, a list of tasks, a test that must pass before the next stage starts, and the documents to update.

- **Decisions** go in [DECISIONS.md](DECISIONS.md), one entry each, with the reason.
- **What was done** goes in [BUILD_LOG.md](BUILD_LOG.md), one entry per work session.
- **This file** shows the plan and the current status. Tick tasks off as they're done.

## Where we start (22 Dec 2026)

The repo is a copy of RAG Policy Assistant. What it has, and what has to change:

| Part | Now | Needs |
| --- | --- | --- |
| `rag_system.py` | Loads documents from Google Drive (`drive_loader.py` isn't in this repo). Old prompt. The prompt forbids citations. One collection, `drive_docs`. | Load local PDFs and text. New prompt that **requires** citations and declines when evidence is weak. Report, chapter, page and figure on every chunk. |
| `chunking.py` | Recursive chunking with overlap, plus table chunks. | Keep `chunk_text`. Chunks must not cross page boundaries, so each chunk has one page. |
| `app.py` | Plain chat with a "How this answer was found" panel. Old title. | Galaxy-themed UI from the mockups. Keep the panel. |
| `eval/run_eval.py` | Runs questions, checks retrieval and answers separately, resumes after a quota stop. Has no question file. | Add `eval/questions.json` with the 50 tests. Add page-reference and decline scoring. |
| `data/` | MCO PDF, Apollo 13 PDF, and Apollo 13 plain text. | Nothing to add for stages 1 and 2. |
| Libraries | No PDF library installed. | One PDF library for text, page numbers and page images (see stage 0). |

## Stages at a glance

| Stage | Result | Test to pass | Status |
| --- | --- | --- | --- |
| 0. Foundations | Clean project, renamed, docs in place, first commit | App starts; old app name and Drive code gone | **Done** 2026-12-22 |
| 1. Mars Climate Orbiter text | MCO report indexed with page numbers | MCO typed tests (1–5, 12, 14) | **Done** 2026-12-22: 7 of 7 |
| 2. Apollo 13 text | Chapters 4 and 5 indexed, with PDF page numbers | Apollo 13 typed tests (6–10, 13) | **Done** with exception: 4 of 6 answers pass; t10 and t13 carried to stage 3 (owner, 2026-12-22) |
| 3. Citations and declining | Every answer cites report and page; weak evidence gets no answer | All 14 typed tests; page references 9 in 10 | **Done** 2026-12-25. Exit test passed on gemini-3.5-flash-lite (D-043), now the app's only answer model (D-048). Latest run: 14 of 14 starter tests, 29 of 30 overall, right page cited 22 of 22, 0 wrong details |
| 4. Galaxy UI | Start screen, answer view, follow-ups, Surprise me | Manual walkthrough against both mockups | **Done** 2026-12-25: walkthrough passes against both mockups (D-044 to D-051) |
| 5. Figures | Reviewed figure descriptions in the index; figures shown with answers | Figure questions return the right figure | **Done** 2026-12-26: 25 of 25 figure questions find their figure, all descriptions approved (D-052 to D-055). Answers: 28 of 30 tests, 24 of 25 figure questions, 2 wrong details to fix in stage 7 |
| 6. Photo questions | Upload a photo of a figure and ask about it | 20 image tests: 18 matched, all unrelated photos declined | **Done** 2026-12-26: 20 of 20 (D-056 to D-059) |
| 7. Full test and launch | 50 tests run, misses recorded, demo and case study published | All pass bars in the product plan | In progress. All pass bars met on 2026-12-27 ([test results](eval-results.md)). Online since 2026-12-27 at [mission-les-sons-rag.streamlit.app](https://mission-les-sons-rag.streamlit.app/). [Case study](case-study.md) written. Left: add it to the portfolio (owner) |

The product plan's build order has 6 steps. This plan keeps the same order and adds stage 0 (cleanup) and stage 4 (the UI, which the mockups define). Stage 3 here is product-plan step 3, and so on.

---

## Stage 0. Foundations

**Goal:** a clean starting point, with nothing left from the old project and every later change recorded.

Tasks:

- [x] Create `docs/` with the product plan, this build plan, the decision log and the build log.
- [x] Add `CLAUDE.md` with the documentation rule, so every session follows it.
- [x] Rename everything from RAG Policy Assistant to Mission Lessons Assistant (title, page title, captions, error messages).
- [x] Remove the Google Drive code path. `build_index()` is gone; `ingest.py` builds the index from `data/` in stage 1 (D-017).
- [x] Rename the collection from `drive_docs` to `mission_reports`.
- [x] Add the PDF library (D-009) to `requirements.txt` and install it. pypdfium2 5.16.0.
- [x] Move settings (models, `TOP_K`, chunk size, paths, report list) into one `config.py`.
- [x] Write a `README.md`: what it is, how to set it up, the NASA credit and disclaimer.
- [x] Make the first git commit.

**Exit test:** `streamlit run app.py` starts with the new name and shows "index not built yet" cleanly. Searching the code for the old app name and "drive" finds nothing.

**Update:** BUILD_LOG, DECISIONS (any new ones), this table.

---

## Stage 1. Mars Climate Orbiter text

**Goal:** the clean report answers its own questions, with the right page.

Tasks:

- [x] Write `ingest.py`. It reads `Mars Orbiter Mishap.pdf` page by page and stores per page: report, PDF page number, printed page number, text.
- [x] Answers cite PDF page numbers (D-005). Store the printed page too, and check how the two relate on every page. Result: the same on every numbered page (2–48); page 1 has no number.
- [x] Chunk within each page. Metadata on every chunk: `report`, `mission`, `pdf_page`, `printed_page`, `section`, `kind=text`.
- [x] Build the index with `python ingest.py`. Keep it rebuildable from scratch. 277 chunks; resumes after a quota stop (D-026).
- [x] Open the PDF and confirm the page for tests 1–5. Fix the references in the test set if they're wrong, and record the fix.
- [x] Write `eval/questions.json` with tests 1–5, 12 and 14, including evidence snippets copied from the page.
- [x] Update `run_eval.py`: new question file, reports instead of Drive documents, page-hit check.

- [x] Added hybrid search (meaning + keywords) after test 2 failed on search (D-024).
- [x] Timeouts and overload fallback after Gemini 503/504 errors (D-025).

**Exit test:** for tests 1–5, the evidence is retrieved and the answer is correct. Test 12 is declined. Test 14 is refused. (Citations come in stage 3, so the answer text isn't checked for pages yet.)

**Update:** BUILD_LOG with the eval results, test set fixes, DECISIONS.

---

## Stage 2. Apollo 13 text

**Goal:** chapters 4 and 5 of the scanned report answer correctly, with PDF page numbers.

Tasks:

- [x] Find where chapters 4 and 5 start and end, in both the PDF and the plain text. Text lines 4053–7766; PDF pages 108–208.
- [x] Use the plain text for the words (D-006). Extract the PDF text layer only to find which page each passage is on.
- [x] Give each paragraph the PDF page whose text matches it best, keeping pages in order (D-030), then chunk per page and section.
- [x] Spot-check numbers and names in the plain text against the page images. Fixed a repeated block, 24 degree signs and 6 errata (D-029).
- [x] Record chapter, part, and finding number where the text has them (tests 6–10 cite findings).
- [x] Check every number in tests 6–10 against the page image, not the extracted text. Pages 144, 169, 175, 176, 177, 185, 200.
- [x] Add tests 6–10, 11 and 13 to `eval/questions.json`.

**Exit test:** tests 6–10 and 13 pass on retrieval and answer. The page given for each test chunk matches the page image.

**Update:** BUILD_LOG with the text comparison results, DECISIONS (D-006 result).

---

## Stage 3. Citations and declining

**Goal:** every answer names its report and page, and the app declines when the reports don't have the answer.

Tasks:

- [x] New system prompt: answer only from the excerpts, cite each claim with a numbered marker that points to an excerpt, never say "according to NASA", name the report and page instead, decline with "I couldn't find that in the reports", correct false premises (test 13), keep a factual tone.
- [x] Ask Gemini for structured output (JSON: answer text, citations used, answered yes/no), so citations can be checked in code instead of parsed from prose.
- [x] Drop any citation that doesn't point to a retrieved excerpt.
- [x] Questions that name neither mission (t11) search each report separately and take the best from each, so one report can't crowd out the other.
- [x] Carried from stage 2: t10 (answer left out the 7.5 → 0.1 mm Hg drop) and t13 (declined a false premise instead of correcting it) must pass. (Both pass on the fallback model after D-042.)
- [x] Check the new prompt on the main model, which the app tries first (D-043). Not part of the exit test; needed before launch. (Dropped: the app no longer uses that model, D-048.)
- [x] Add a pre-check: if the closest chunk is further than a set distance, decline without calling the generation model (D-008). Tune the distance on the test set and record the number.
- [x] Return a result object: answer, citations (report, page, quote), declined yes/no, trace.
- [x] Add scoring to `run_eval.py`: page reference correct, declined when it should be.
- [x] Write the rest of the 30 typed questions (16 more), with answers and pages checked on the page.

**Exit test:** all 14 starter tests pass. 0 invented facts. Page reference correct in at least 9 of 10 answers. Tests 12 and 14 declined.

**Update:** BUILD_LOG with scores, DECISIONS (prompt, threshold).

---

## Stage 4. Galaxy UI

**Goal:** the Streamlit app looks and behaves like the two mockups.

Tasks:

- [x] Galaxy background and dark theme: `.streamlit/config.toml` plus injected CSS. Background image must be free to use (not a NASA image with another copyright holder); record its source and licence. (Drawn by a script, D-044.)
- [x] Start screen: heading "Two space missions went wrong. Ask why.", the line under it, one card per mission (name, year, one-line summary, four questions), Surprise me, "What did the two failures have in common?".
- [x] Answer view: question as heading, answer with numbered citation markers, one expander per source ("Mars Climate Orbiter report, page 16") showing the quote and the page image, then "How this answer was found".
- [x] Each source links to the full report, opened at that page.
- [x] Keep exploring: three follow-up questions (D-010). Surprise me picks a question not yet asked this session.
- [x] Questions the app offers (start screen, follow-ups) are a fixed, checked list, so each can carry search wording in the report's own terms, kept next to the question and recorded as a decision. Needed for t19 ("How close to Mars did it get?"): the report says "periapsis ... 57 km", which plain search misses (D-037). (Done for t16, t19, t20 and t26, D-047.)
- [x] Start over clears the session.
- [x] Declined answers show the message plus three questions the app can answer.
- [x] Footer: "Includes NASA source material. NASA hasn't reviewed or endorsed this app." No NASA logo, no NASA in the name.
- [x] Input box at the bottom: "Ask your own question".
- [x] Log unanswered questions without names to a Google Sheet, or `logs/unanswered.jsonl` when running locally (D-011). Footer says such questions are saved without names. (D-049, D-050.)

**Exit test:** a walkthrough with screenshots of the start screen, an answer, a declined answer, Surprise me, Start over. Compare with the mockups and save the screenshots in `docs/screenshots/`.

**Update:** BUILD_LOG with screenshots, DECISIONS (follow-up method, logging, background image source).

---

## Stage 5. Figures

**Goal:** figures from both reports can be found and shown with answers.

Tasks:

- [x] List the figures in scope: the four MCO figures, and Apollo 13 figures in chapters 4 and 5 (damaged service module, bay with panel removed, figure 4-16, wiring and system diagrams). Skip any image credited to someone other than NASA.
- [x] Save each figure as an image in `data/figures/`, with report, page and figure number.
- [x] Ask Gemini once per figure for a short description: what it shows, labels, parts, visible text. Save to `data/figures.json`. Never call it again for a figure that already has one (free quota).
- [x] Review every description by hand. Each entry has `reviewed: true/false`. Only reviewed ones go in the index. *(Owner approved all 28 on 2026-12-25.)*
- [x] Add figure descriptions to the same index with `kind=figure`. *(28 added on 2026-12-26.)*
- [x] When an answer's sources include a figure, show it under the answer.
- [x] Add figure questions to the test set. *(25 written, in `eval/figure_questions.json`; search 25 of 25, answers 24 of 25.)*

**Exit test:** questions about each figure retrieve that figure. Every description in the index is reviewed.

**Update:** BUILD_LOG with the figure list and any description corrections.

---

## Stage 6. Photo questions

**Goal:** a person uploads a photo or screenshot of a figure, and the app says what it shows and answers questions about it.

Tasks:

- [x] Add photo upload next to the input box.
- [x] Send the photo to Gemini for a description in the same format as the stored figure descriptions. Don't identify people. *(Built and tested, then replaced: the photo is compared with the figures directly and never goes to Gemini, D-056.)*
- [x] Search with that description. If it matches a figure closely enough, answer about that figure and cite its page. If not, decline (D-012). *(The match uses D-056 and D-057.)*
- [x] Collect the 20 image tests: clear figures, angled, cropped and blurred copies, look-alike diagrams, unrelated photos. Store in `eval/images/` with the expected figure (or "decline").
- [x] Add image tests to `run_eval.py`.

**Exit test:** 18 of 20 images matched to the right figure. Every unrelated photo declined.

**Update:** BUILD_LOG with results and each miss.

---

## Stage 7. Full test and launch

**Goal:** prove the pass bars and publish.

Tasks:

- [x] Clear the launch queue below. *(Last item closed on 2026-12-30.)*
- [x] Run all 50 tests. Score search and answer separately. *(30 of 30 typed, 20 of 20 pictures, 0 invented facts.)*
- [x] Record every miss with its cause (search, answer, page, figure) in [eval-results.md](eval-results.md).
- [x] Fix, rerun, and record each round.
- [x] Deploy to Streamlit Community Cloud with the built index. Add the API key and the two Sheet settings to its Secrets. *(The index is on GitHub (D-068). Steps for the owner: [DEPLOY.md](DEPLOY.md).)*
- [x] Write the case study: problem, approach, decisions, results, what didn't work. *([case-study.md](case-study.md), approved by the owner on 2026-12-27.)*
- [ ] Add to the portfolio only after every pass bar is met.

### Launch queue

Everything that has to be fixed or checked before launch, most important first. New misses go here too.

**Wrong answers (must be fixed: the bar is 0 invented facts)**

- [x] 1. **t07**, how long the tank heater ran: sometimes says the 8-hour emptying was "during" the countdown test. The report puts it after. *(Fixed: 5 of 5 runs (D-060).)*
- [x] 2. **f05**, the service module with its panel off: describes the foil on the removed panel (figure 4-8) as the inside of the bay. *(Fixed: 5 of 5 runs (D-060). It also no longer says that the in-flight photo shows oxygen tank 2.)*
- [x] 3. **t27**, how many recommendations the Apollo 13 board made: declines. The answer is nine. *(Fixed: 5 of 5 runs (D-060).)*
- [x] 4. Run each fixed question at least 5 times. t07 comes and goes, so one good run proves nothing. *(Done with `eval/repeat.py`.)*
- [x] 10. **Figure 4-14**, the route: 1 of 6 answers to a photo of it called the engine burn at 79:28 "a landing event". Make the description clearer: "an engine burn at PC + 2 hr (79:28) to move the landing point to the Pacific". *(Done (D-065): 0 of 7 answers.)*
- [x] 11. **Stray words** in an answer, seen twice: "in Regents atmosphere" (t30) and "path around crystalline phases" (figure 4-14). Find out how often it happens and stop it. *(The app now checks for them and asks again (D-064). The cause isn't known: watch the log.)*

**Weak answers (true, but not the best answer)**

- [x] 5. t20 (misses the main reasons), t30 (doesn't say outright that no crash on the surface is reported), f06 (says "oxygen tanks"; the photo marks only tank 2's place), f20 (little on the route itself), i12 (asked about the oxygen graph, it adds water and power). *(All fixed. i12 last, on 2026-12-30: the question now names the figure, and 12 of 12 answers about the three supply graphs give only the supply shown (D-071).)*

**Before it goes online**

- [x] 6. Save the embeddings of the offered questions in a file. Now each start makes them again, out of 1,000 free requests a day. *(Done (D-061).)*
- [x] 7. Try 5 to 10 real phone photos of figures, on paper and on a screen. The 20 image tests are made by code. *(8 photos of a screen: 8 of 8 right. No paper copies to try.)*
- [x] 8. Check that the app with photo matching fits in the memory Streamlit Community Cloud gives. *(Highest use 637 MB on this computer; 690 MB is guaranteed (D-062). Online it handled 7 test visitors at once, 3 of them with photos, and two 48-megapixel photos at once, without stopping. Its exact memory use wasn't measured.)*
- [x] 9. Confirm that the test row in the unanswered-questions Google Sheet looks right, then delete it. *(Owner. On 2026-12-27 the owner found no test row in the Sheet, though the script accepted it. A second row was sent that day and accepted too. The owner saw that one in the same Sheet and deletes it. Why the first is missing isn't known, so check for a row again once online.)*
- [x] 12. Make the first photo after a start faster. It took 6 to 15 seconds here, and the online computer may be slower. *(Done (D-066): matching the first photo takes 1.2 seconds instead of 6.3.)*
- [x] 13. When Gemini is overloaded, a question can fail after 5 tries. It happened to 3 of 75 test questions on 2026-12-27. Check what the reader sees, and how long they wait. *(Done (D-067): a clear message, a Try again button, and never more than about a minute. Questions can still fail while Gemini is overloaded.)*
- [x] 14. On a phone, Streamlit's red badge covers part of the send button. Seen only online. *(Fixed (D-069).)*

**Exit test (from the product plan):** 0 invented facts, 27 of 30 typed questions fully correct, 18 of 20 images matched, page or figure reference correct in 9 of 10 answers, every unanswerable question and unrelated photo declined.

**Update:** BUILD_LOG, eval-results, case study.

---

## Not in this build

From the product plan: judging people, engineering or safety advice, identifying people in photos, recognising any object outside the reports' figures, and training a model. Later, maybe: an embedding model that handles text and images directly, kept only if it beats this version on the same tests. More missions, chosen from logged unanswered questions.
