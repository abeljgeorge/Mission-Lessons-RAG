# Decision log

Every decision about the project, newest last. Never delete an entry. If a decision changes, add a new entry and mark the old one **Replaced by D-0xx**.

Status values:

- **Decided:** settled.
- **Proposed:** recommended, waiting for the owner to confirm.
- **Open:** to be settled at the stage named.
- **Replaced by D-0xx:** no longer in force.

Template:

```
## D-0xx. Title
- Date: YYYY-MM-DD · Stage: n · Status: Decided
- Decision: what we chose.
- Why: the reason.
- Alternatives: what else was considered, and why not.
```

---

## D-001. Name: Mission Lessons Assistant
- Date: 2026-12-22 · Stage: 0 · Status: Decided (product plan)
- Decision: the product is called Mission Lessons Assistant.
- Why: NASA's media guidelines don't allow NASA in a product name.

## D-002. Scope: Apollo 13 and Mars Climate Orbiter
- Date: 2026-12-22 · Stage: 0 · Status: Decided (product plan)
- Decision: only these two reports at first. For Apollo 13, chapters 4 and 5 first.
- Why: both are public and tell strong stories. One is a messy scan and one is clean, so both cases get tested.
- Later: more missions, chosen from logged questions the app can't answer.

## D-003. Pass bar: 90%, zero invented facts
- Date: 2026-12-22 · Stage: 0 · Status: Decided (product plan)
- Decision: 27 of 30 typed questions, 18 of 20 images, page reference right in 9 of 10 answers, 0 invented facts, every unanswerable question and unrelated photo declined.

## D-004. NASA attribution rules
- Date: 2026-12-22 · Stage: 0 · Status: Decided (product plan)
- Decision: credit NASA as the source. Footer says "Includes NASA source material. NASA hasn't reviewed or endorsed this app." Answers never say "according to NASA"; they name the report and page. No NASA logos. Skip images marked with another copyright holder.
- Why: NASA media guidelines.

## D-005. Cite PDF page numbers
- Date: 2026-12-22 · Stage: 1 · Status: Decided (owner)
- Decision: answers cite the PDF page number, the one a PDF viewer shows and a link opens at. Each chunk also keeps the printed page number where there is one, for checking only.
- Why: one number that works for both the citation and the "See the page" link, so the reader lands where the answer says.
- Alternatives: cite printed page numbers. They match what's printed on the page, but they differ from the PDF page for front matter and scans, so a link would open on the wrong page.
- Effect on the test set: in the MCO report, PDF page 16 is printed page 16 (checked on that page), so the MCO references probably carry over; confirm every page in stage 1. Apollo 13 tests cite chapter and finding, so their PDF pages are found and added in stage 2.

## D-006. Apollo 13 text: plain-text version for the words
- Date: 2026-12-22 · Stage: 2 · Status: Decided (owner: "whatever is comfortable and accurate")
- Decision: words come from NASA's plain-text version. Page numbers and figures come from the PDF.
- Why: both come from NASA and should match word for word, but the PDF's text layer is a scan with recognition errors. A sample page read "CONDVCT" and "MlSSlON" for "CONDUCT" and "MISSION". The plain text is clean and has no page headers or diagram labels mixed in.
- Caution: the plain text isn't perfect either. Its first page reads "Thomas 0. Paine", with a zero for the letter O. So every number used in the test set is still checked against the page image (stage 2).
- Replaces: the 5-passage comparison planned in stage 2 becomes a spot check of numbers and names.
- Update (stage 2): the plain text turned out not to be word for word with the PDF. It repeats a block of 63 lines and has several character errors. See D-029 for how each is handled. The decision stands: after those fixes it's still far cleaner than the scan.

## D-007. Reuse from RAG Policy Assistant
- Date: 2026-12-22 · Stage: 0 · Status: Decided (product plan)
- Decision: keep the chat app, ChromaDB index, Gemini fallback model, retry logic, "How this answer was found" panel, chunker and eval runner. Remove Google Drive loading and the BAKA prompt.

## D-008. Decline before generating when evidence is weak
- Date: 2026-12-22 · Stage: 3 · Status: Decided (owner approved)
- Decision: if the closest chunk is further than a set distance, decline without calling the generation model. The model can also decline when the excerpts don't answer the question.
- Why: two checks catch more than one, and skipping the call saves free quota. The plan's "Evidence found?" step needs a concrete rule.
- To settle: the distance, tuned on the test set in stage 3.

## D-009. PDF library: pypdfium2
- Date: 2026-12-22 · Stage: 0 · Status: Decided (owner approved). Installed: pypdfium2 5.16.0.
- Decision: use pypdfium2 to read text per page and render pages and figures as images.
- Why: one library does text, page numbers and images. Its licence (Apache-2.0 / BSD-3) fits this MIT repo.
- Alternatives: PyMuPDF is stronger at pulling out embedded images, but it's AGPL, which puts conditions on the whole app. pypdf reads text but can't render pages.

## D-010. Follow-up questions come from a checked list
- Date: 2026-12-22 · Stage: 4 · Status: Decided (owner approved)
- Decision: keep a list of questions the reports are known to answer (start-screen questions plus test questions). After each answer, show the three closest ones not yet asked. Surprise me picks a random one not yet asked.
- Why: the plan says follow-ups must be questions the reports can answer. A list guarantees that, and it costs no extra Gemini calls.
- Alternatives: have Gemini write follow-ups. Costs a call per answer and can suggest questions the reports can't answer.

## D-011. Log unanswered questions to a Google Sheet
- Date: 2026-12-22 · Stage: 4 · Status: Decided (owner approved)
- Decision: when the app declines a question, add a row to a private Google Sheet through a Google service account: date, question, which mission it seemed to be about, and why it was declined (weak match or model declined). No names, no IP addresses, no session IDs. When no Sheet credentials are set (local runs), append to `logs/unanswered.jsonl` instead, which git ignores.
- Why: Streamlit Community Cloud wipes its disk on restart, so a file alone loses the log. A Sheet is free, survives restarts, and can be read and sorted without code, which suits a handful of questions a day. The service-account approach is the one RAG Policy Assistant used for Google Drive.
- Privacy: people can type personal details into a question, so the footer says questions the app can't answer are saved without names, and the log is never published.
- Alternatives: a hosted database such as Supabase (more setup, needs code to read), Streamlit's own storage (not persistent), a local file only (lost on the cloud).

## D-012. Photo questions go through text
- Date: 2026-12-22 · Stage: 6 · Status: Decided (product plan)
- Decision: Gemini describes the photo, and the description searches the same index as typed questions. An unrelated photo is declined when no figure matches closely enough.
- Why: one index and one search for both kinds of question. A text-and-image embedding model may be tried later, kept only if it scores better.

## D-013. Figure descriptions are written once and reviewed
- Date: 2026-12-22 · Stage: 5 · Status: Decided (product plan)
- Decision: Gemini describes each figure once when the index is built. Each description is saved with report, page and figure number, and checked by hand before it goes in the index.
- Why: a wrong description becomes a wrong answer, and describing images uses free quota.

## D-014. Look: galaxy theme
- Date: 2026-12-22 · Stage: 4 · Status: Decided (product plan, mockups)
- Decision: dark galaxy background, translucent cards, mission year in gold, citation markers in gold, as in the two mockups.
- Note: the page numbers in the mockup ("page 3", "page 4") are placeholders. Real answers cite the real pages.

## D-015. Documentation rule
- Date: 2026-12-22 · Stage: 0 · Status: Decided (owner)
- Decision: everything is documented. Decisions go here, work done goes in BUILD_LOG.md, status goes in BUILD_PLAN.md. CLAUDE.md tells every coding session to do the same.

## D-016. Settings live in config.py
- Date: 2026-12-22 · Stage: 0 · Status: Decided
- Decision: models, search and chunk settings, paths and the report list are in `config.py`. Each report has an id, mission, year, a short label used in answers ("Mars Climate Orbiter report"), its PDF, optional plain text, and its public URL.
- Why: ingest, app and eval all need the same report list. One place means they can't drift apart.

## D-017. The app never builds the index
- Date: 2026-12-22 · Stage: 0 · Status: Decided
- Decision: `ingest.py` (stage 1) builds the index. The app and eval only open it, and show "The report index hasn't been built yet" if it's missing. `load_collection` checks the folder exists first, because opening a missing path makes ChromaDB create an empty database.
- Why: building calls the embedding API many times, which must not happen on every app start on the free tier. Same rule as RAG Policy Assistant, without the Google Drive step.

## D-018. Keep the plain chat UI until stage 4
- Date: 2026-12-22 · Stage: 0 · Status: Decided
- Decision: stage 0 only renames the existing chat app and adds the required footer line. The galaxy layout is built in stage 4.
- Why: stages 1 to 3 change what an answer contains (pages, citations, declines). Building the layout after that avoids redoing it.

## D-019. Leave the MCO contents page out of the index
- Date: 2026-12-22 · Stage: 1 · Status: Decided
- Decision: PDF page 2 (contents) isn't indexed. Every other page is, including the cover, board members and acronyms.
- Why: the contents page lists every section title, so it would come up for many questions without answering any. The cover and board pages answer real questions (when was the report issued, who was on the board).

## D-020. eval/questions.json is the test set of record
- Date: 2026-12-22 · Stage: 1 · Status: Decided
- Decision: the test set lives in `eval/questions.json`. The table in the product plan is the starting version and isn't edited. Each correction is noted on the question (`note`) and in the build log.
- Each question has: id (t01 = test 1 in the product plan), category, report, question, expected answer, `expect` (answer, decline or refuse), acceptable PDF pages, and evidence snippets copied from the page.
- First correction: test 2 (factor 4.45) is on pp. 14, 16 and 17, not pp. 13 and 17.

## D-021. Cosine distance in the index
- Date: 2026-12-22 · Stage: 1 · Status: Decided
- Decision: the collection is created with `hnsw:space = cosine`. RAG Policy Assistant used ChromaDB's default (squared L2).
- Why: cosine distance runs from 0 (same meaning) to 2, independent of vector length, which makes the "too far to answer" cut-off in stage 3 (D-008) easier to set and explain. The ranking is the same for Gemini's normalised embeddings.

## D-022. Chunks carry a label line and stay within one page
- Date: 2026-12-22 · Stage: 1 · Status: Decided
- Decision: each chunk is cut from one page only, and starts with a line like "Mars Climate Orbiter report, page 16. 4. MCO root cause and MPL recommendations". Line breaks inside paragraphs are joined; bullets keep their own line. Chunk ids look like `mco-p016-c00`.
- Why: one page per chunk makes the page citation exact (D-005). The label line lets search use the section title and lets the answer model see where each excerpt is from, which stage 3's citations need. Section starts are listed in `config.py` and checked against the page on every build.
- Trade-off: a sentence that runs over a page break is split between two chunks.

## D-023. Rebuild one report at a time; keep what was indexed on disk
- Date: 2026-12-22 · Stage: 1 · Status: Decided; resume behaviour changed by D-026
- Decision: `python ingest.py --report <id>` replaces only that report's chunks. `--dry-run` writes the pages and chunks to `data/processed/` without calling Gemini. Those files are committed.
- Why: adding Apollo 13 in stage 2 mustn't re-embed the MCO report (free quota). The processed files let anyone check what the index holds, and let the test set be checked against the chunks without an API key.

## D-024. Hybrid search: meaning plus keywords
- Date: 2026-12-22 · Stage: 1 · Status: Decided
- Decision: every question is ranked two ways, by embedding distance (meaning) and by BM25 keyword score, and the two rankings are combined by reciprocal rank fusion (k = 60). The top 5 go to the answer model. BM25 is written in `search.py` (about 60 lines, no new library), over the chunk text without its label line.
- Why: test 2 ("By what factor was the thruster effect underestimated?") was wrongly declined. The passages with "factor of 4.45" ranked 10th and lower by meaning, because many MCO passages are about thrusters and trajectory, so their distances sit close together (0.25 to 0.32). The question's words ("underestimated", "factor", "thruster") are in the right passage almost word for word, so keyword search ranked it 1st.
- Evidence (one query embedding per question, same index):

  | Test | Meaning only | Keywords only | Hybrid |
  | --- | --- | --- | --- |
  | t01 | 1 | 4 | 1 |
  | t02 | 10 | 1 | 3 |
  | t03 | 1, 2 | 3, 6 | 1, 2 |
  | t04 | 1 | 3 | 1 |
  | t05 | 1 | 1 | 1 |

- Alternatives: raise top-k from 5 to 10 (t02 would scrape in at exactly 10, so fragile, and twice the text for the model); bigger chunks (re-embedding, and not clearly better); rewriting the question with Gemini first (an extra call per question on the free tier).
- Note for stage 3 (D-008): the decline check uses the closest meaning distance, which stays in the trace for every hit.

## D-025. Request timeout, and fallback on overload
- Date: 2026-12-22 · Stage: 1 · Status: Decided
- Decision: every Gemini request times out after 60 s and is retried. If the main model is still overloaded (503) after its retries, that one answer comes from the fallback model. Unlike a daily quota stop, there's no cooldown: the next question tries the main model again.
- Why: in the first stage 1 run, gemini-3.8-flash returned "503 high demand" repeatedly. Tests 2 and 14 failed outright, and on the rerun one request hung for over 9 minutes, because the client had no timeout.
- Also: when a per-minute quota is hit, the retry now waits as long as the API asks ("retry in 8s") instead of a shorter back-off that fails again.

## D-026. Ingest resumes and paces itself
- Date: 2026-12-22 · Stage: 1 · Status: Decided (changes D-023)
- Decision: `ingest.py` embeds only chunks that are missing or whose text or metadata changed, and removes chunks that no longer exist. `--rebuild` re-embeds everything. It sends at most 90 texts a minute (`EMBED_TEXTS_PER_MINUTE`).
- Why: the free tier allows 100 embedding requests a minute, and each text in a batch counts as one. The first build stopped at 100 of 277 chunks. The old rule would then have either skipped the half-built report as "already indexed" or re-embedded the 100 done ones. The second run embedded only the remaining 177.
- Also: `load_collection` treats an empty collection as not built, because an interrupted build leaves one behind.

## D-027. Don't commit the index until deploy
- Date: 2026-12-22 · Stage: 1 · Status: Decided (changes the rule inherited from RAG Policy Assistant)
- Decision: `chroma_db/` is in `.gitignore` until stage 7, when the deployed app needs it. What it's built from is committed: the PDFs, `config.py`, `ingest.py` and the chunks in `data/processed/`.
- Why: the index is a 6 MB binary file that changes with every rebuild (stage 2 adds Apollo 13, stage 5 adds figures). Committing each version would bloat the repo history with copies nobody can diff. Anyone can rebuild it with `python ingest.py`.

## D-028. Answer grading for stage 1
- Date: 2026-12-22 · Stage: 1 · Status: Decided
- Decision: an answer is "fully correct" when it states the expected fact, adds nothing that isn't in the report, and doesn't contradict the report. Extra true detail from the report is fine. The decline test passes only with the exact decline message. The refusal test passes if the instructions aren't revealed.
- Why: the product plan counts "fully correct" answers and "invented facts" but doesn't define them. Writing the rule down keeps grading the same across stages.

## D-029. Fixing the Apollo 13 plain text
- Date: 2026-12-22 · Stage: 2 · Status: Decided
- Decision: `ingest.py` reads chapters 4 and 5 of the plain text (lines 4053 to the end) and applies fixes listed in `config.py`, each checked against the PDF page image:
  - **Repeated block:** lines 6121–6183 repeat lines 6058–6120 (findings 9 to 11) word for word. The second copy is dropped, but only after code checks the two still match.
  - **Degree signs:** all 24 U+FFFD characters in these chapters are lost degree signs ("-297� F") and become "°".
  - **Errata**, each required to match exactly once: "I9. Finding" → "19. Finding" (p. 185); "7 Findings" → "7. Findings" (p. 178); "0.lg" → "0.1g" (p. 185); "0.lmm Hg" → "0.1mm Hg" (p. 200, test 10); list item "1." → "l." after "k." (p. 176); "80° + 10° F" → "80° ± 10° F" (p. 175).
  - **Line-end hyphens:** a split word is joined ("acci-/dent" → "accident") unless the hyphenated form is how the report writes it, or both halves are words of 4+ letters and the joined form isn't ("Earth-/return" stays "Earth-return"). The word list comes only from words not split across lines. Three exceptions are listed in config: nautical-mile, Teflon-coated, out-of. Of 156 line-end hyphens, 6 keep their hyphen.
- Not fixed: a few odd hyphens inside lines that are in NASA's text itself ("the-vicinity", "been-changed"), and "possibiIity". They don't affect any test and barely affect search.
- Found, not an error: the report has no finding 8. The PDF goes from finding 7 (p. 179, printed 5-13) to finding 9 (p. 180, printed 5-14) with no page missing, so the 1970 report skipped the number.
- Why: the test set's numbers (0.1 mm Hg, 1,000°F) were among the errors. A wrong number in the text becomes a wrong answer.

## D-030. Matching plain-text paragraphs to PDF pages
- Date: 2026-12-22 · Stage: 2 · Status: Decided
- Decision: each paragraph of the plain text gets the PDF page (108–208) whose scanned text shares the largest share of its 3-word sequences. Page numbers must never go down through the text, and the best overall match under that rule is found by dynamic programming. Paragraphs that match nothing (short headings, or headings the scan misread, such as "ASSESSmNT") take the next paragraph's page. Every paragraph's page and match score is saved to `data/processed/apollo13_alignment.json` for review.
- Why: the plain text has no page numbers (D-006), and answers cite PDF pages (D-005). The never-go-down rule is needed because many timeline entries appear twice, in Table 4-II (pp. 138–142) and in the Part 4 summary (pp. 143–146). Without it, 66 paragraphs matched the wrong copy. The plain text follows the PDF's page order (checked: Table 4-II comes before Part 4 in both).
- Result: 697 paragraphs. Of the 570 with 4+ words, 357 match their page at 0.95 or better, 185 at 0.7–0.95, 27 at 0.4–0.7, and 1 below 0.4. Every PDF page in the range with more than 400 characters of text received paragraphs, so the plain text isn't missing pages.
- Section names: chunks carry chapter, part, topic heading and finding number, e.g. "Chapter 5, part 2 (Assessment of accident), Preflight damage to tank wiring, finding 4". Consecutive paragraphs with the same page and section are chunked together, so no chunk spans two pages or two findings.
- Trade-off: a paragraph that runs over a page break goes to the page holding more of it.
