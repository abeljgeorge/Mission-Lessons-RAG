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
- Date: 2026-12-22 · Stage: 4 · Status: Proposed (owner asked for a suggestion)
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
