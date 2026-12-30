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

## 2026-12-30 · After launch: "What is this?"

- **Found:** the owner asked "what is this?" on the live app, meaning the app, and got an answer about seven unrelated figures that began "The excerpts describe". The limit for a close match is 0.35 and this question scores 0.348. In capitals it scores 0.358, which is why the log had it as declined. "What is this page?", "What is this for?", "What am I looking at?", "Explain this" and "What's going on here?" also got through.
- **Done:** these, "How does this work?" and "How do I use this?" now get the reply about the app when no figure is on the screen (D-073).
  - Under an answer that shows a figure, they are about that figure, photo or not. The first version gave the reply about the app there, and the owner asked for the figure to be explained.
- **Tests:**
  - `eval/check_about.py`: 123 of 123 for the reply about the app, and 35 of 35 for pointing at a figure.
  - In the app: "what is this?" on the start screen gets the reply. Sent with a photo of figure 4-16 it still explains the figure, and so does "What is this for?" typed afterwards. Typed under an answer that shows the ground test photo (page 7), it explains that photo, and "What does this picture show?" explains the Mars path diagram. "What is the capital of France?" is still declined after that. An offered question is still answered with sources. The full question tests were not run again: none of them gets this reply.
- **Also seen:** the check for stray words (D-064) flagged another ordinary word, "drove". Not changed.
- **Decisions:** D-073.

## 2026-12-30 · After launch: questions about the app itself

- **Done:**
  - The owner went through the unanswered questions logged so far: 11 rows, all from 2026-12-27, most of them our own tests. "What is this chatbot about", asked twice, should get a reply. The other declines are right.
  - Questions about the app now get a fixed reply that says what it covers, where answers come from and how to ask (D-072). It's in the new `about.py`, checked before the search. Under it, the app offers one question per mission and the one about both.
- **Found:** both questions were stopped by the distance check, before the answer model saw them, so a change to the instructions alone wouldn't have helped.
- **Tests:**
  - `eval/check_about.py` (new, no Gemini requests): 110 of 110. 15 wordings get the reply. 95 questions don't, among them all the test questions and all those the app offers.
  - In the app, with Streamlit's test runner: the reply appears on the start screen and after an answer, with no Gemini request and nothing logged. An offered question is still answered with sources, and "What is the capital of France?" is still declined and logged.
  - The question tests weren't run again: none of them gets the new reply, and nothing else in how they're answered changed.
- **Decisions:** D-072.

## 2026-12-30 · After launch: the oxygen graph answer, tested

- **Done:** tested the change from 2026-12-27 that names the figure in a photo question. It works and stays (D-071). Launch queue item 5 is closed, and with it the queue.
- **Tests:**

  | Test | Result |
  | --- | --- |
  | Photos of the three supply graphs, "How much was left at the end?" | 12 of 12 give only the supply shown: oxygen 6, water 3, power 3. Before: 1 of 13 |
  | Oxygen graph, "How does this compare with the water and power that were left?" | 3 of 3 give all three |
  | 20 image tests | 20 of 20: 14 matched, 6 declined, right page cited 14 of 14, 0 invented facts |

  The new image results are in `eval/results_images.json`. The photos of the water and power graphs were made with `tools/make_test_photos.py` and aren't in the test set. The typed questions weren't run again, because the change only affects questions about a photo.
- **Found:**
  - The check for stray words (D-064) flagged "fell", an ordinary word, in one comparison answer. Asking again failed, so the first answer was used, and it was right. A false alarm costs one extra Gemini answer. Not changed.
  - Gemini was briefly overloaded 5 times. The retries handled it.
- **Decisions:** D-071.
- **Next:** the owner adds the project to the portfolio.

## 2026-12-27 · After launch: the oxygen graph answer

- **Done:**
  - Measured the problem on photos of all three supply graphs, asking "How much was left at the end?". 12 of 13 answers added the other supplies. The cause is one passage on page 199 that lists all three together.
  - First try, a rule in the instructions for photo questions: no better, 4 of 4 answers still added them. Taken out.
  - Second try: the question now names the figure, "Question, asked while looking at Figure 4-19: Usable remaining oxygen". The typed questions that name the supply (f23 to f25) don't have the problem. Not tested that day: the daily limit was reached.
- **Found: the free limit is 500 answers a day** (`GenerateRequestsPerDayPerProjectPerModel-FreeTier`). The day's test runs used it up at about 21:00 IST. The live app shares it, so until about 13:30 IST on 2026-12-28 it tells visitors that the daily limit is reached. DEPLOY.md said 1,000, which is the limit for embeddings; corrected.
- **Decisions:** none that day.
- **Next**, after the reset, about 45 answers: the three graphs (6, 3 and 3 times), a question that asks for a comparison, and the 20 image tests. If they pass, commit and push.

## 2026-12-27 · Old app name removed from the docs and the history

- **Done:**
  - The name of the earlier app this code came from was still in 8 lines of BUILD_LOG, BUILD_PLAN and DECISIONS, and in the message of the first commit. Those lines now say "old" or "RAG Policy Assistant".
  - The git history was rewritten so that past versions don't have it either, and `main` on GitHub was replaced.
- **Found:** it was never in the code of this repo, only in the docs.
- **Tests:** all 429 objects in the rewritten history searched: name not found. Still 24 commits, with the same authors and dates; only the three documents differ. No code changed, so the question tests weren't run.
- **Decisions:** D-070.
- **Note:** every commit has a new id. A copy cloned before this has to be cloned again.

## 2026-12-27 · Stage 7: case study

- **Done:**
  - The badge fix (D-069) is live: on a phone-sized window, the question box ends at 786 pixels and the badge starts at 798.
  - [case-study.md](case-study.md), written for people who look at the owner's portfolio. The owner approved it as drafted. The start and answer screenshots were taken again, from the live app.
- **Checked:** every number and claim against this log, the decisions and the saved results of the first run.
- **Decisions:** none.
- **Next:** the owner adds it to the portfolio. Optional: try the app with 3 to 5 people, and launch queue item 5 (extra details in some answers).

## 2026-12-27 · Stage 7: online

- **Done:**
  - The owner put the app online: https://mission-les-sons-rag.streamlit.app/. A declined question arrived in the Google Sheet, and a photo straight from the owner's phone worked.
  - The question box now sits above Streamlit's badges (D-069).
- **Tests on the live app:**

  | Test | Result |
  | --- | --- |
  | Screen checks | 20 of 20 |
  | Upload checks | 15 of 15, on the second run |
  | 6 of the hardest test questions (t02, t07, t13, t27, t30, f20) | 6 right, right pages, 3 to 10 seconds each |
  | Two 48-megapixel photos at once | both matched, answers after 5 and 18 seconds |
  | Badges and question box, 4 window sizes | covered in 3 before the fix, in none with it (tried in the test browser only) |

  - The start screen appears in 4 to 10 seconds.
  - After the fix, on our own computer: screen checks 20 of 20.
- **Found:**
  - In the first upload run, one check timed out. It most likely pressed Enter while the photo was still uploading. Streamlit locks the send button until then, so the question can't go off without its photo. The check now waits, as a person would.
  - One local check failed once, because the live and local tests together went over Gemini's 15 answers a minute. Visitors share that limit too, and get the "too busy" message with Try again.
  - t30: the sentence on what happened to the spacecraft had no source number; the next two did.
  - The tests added about 4 rows to the Sheet.
- **Decisions:** D-069.
- **Next:** the case study.

## 2026-12-27 · Stage 7: ready to go online

- **Done:**
  - The search index is on GitHub (D-068), with fixed versions of `numpy` and `pillow`.
  - [DEPLOY.md](DEPLOY.md): steps for the owner to create the app on Streamlit Community Cloud, and what to check afterwards.
- **Tests:**
  - A fresh copy of the repo, with the Gemini key only in Streamlit's Secrets: screen checks 20 of 20, upload checks 15 of 15.
  - All required packages have ready-made versions for Debian 11, which Streamlit's servers run, on Python 3.12 and 3.14. OpenCV needs no extra system packages. The app itself has only been run on Windows with Python 3.14.
  - The index holds nothing but the 774 passages and descriptions: no keys, addresses or file paths from this computer.
- **Found:** the owner looked at the right Sheet. The second test row arrived; the first never did, though the script answered "ok". The cause isn't known. The checks in DEPLOY.md include a new row.
- **Decisions:** D-068. D-027 marked.
- **Next:** the owner creates the app. Then check it online: a new row in the Sheet, a photo straight from a phone, and memory (launch queue item 8).

## 2026-12-27 · Stage 7: busy Gemini, faster first photo, test report

- **Done:**
  - When Gemini is busy: a message while the app keeps trying, a wait of about a minute at most, and a Try again button (D-067).
  - The figures' details are saved in a file, so the first photo is as fast as later ones (D-066).
  - The test report: [eval-results.md](eval-results.md). Every pass bar in the product plan is met.
  - Small fixes: an image test that fails no longer stops `run_eval.py` at the summary. Two questions starting at the same moment can no longer close each other's Gemini connection; that was seen once in `eval/repeat.py`, and the app itself opens the connection at its start. "Impending" is on the list of everyday words.
- **Tests:**

  | Test | Result |
  | --- | --- |
  | 30 typed tests, run again | 30 of 30, no wrong details |
  | 20 image tests, run again | 20 of 20, no wrong details |
  | Busy Gemini in the real app, with pretend errors | 16 of 16: it recovers, it stays busy, with a photo, on a phone-sized window, daily limit, another error |
  | Longest wait, worked out with pretend errors | 51 seconds |
  | Matching with and without the saved file, 28 pictures | identical |
  | Saved file with a changed figure, a missing figure, or damaged | same details as without it |
  | Screen and upload checks | 20 of 20 and 15 of 15 |

  - The saved results in `eval/` are still those of the scored run earlier today. The 25 figure questions weren't run again: nothing that's sent to Gemini changed.
  - Time per answer: 1.9 to 8.3 seconds. 6 of 36 requests got "overloaded" (503) first, and all recovered.
  - Highest memory use: 638 MB, as before.
- **Found:** the owner sees no test row in the Google Sheet. The script answers "ok" when it's sent a row, and nothing was saved to the local file instead. A second test row was sent today. Not solved yet: the script may be attached to a different Sheet, or write to another tab.
- **Decisions:** D-066, D-067.
- **Next:** find the test row, then put the app online.

## 2026-12-27 · Stage 7: stray words and the route figure

- **Done:**
  - An answer with a word that doesn't belong is asked for once more (`stray_words.py`, `data/everyday_words.txt`, D-064).
  - The description of figure 4-14 explains "PC + 2 hr" as an engine burn, approved by the owner (D-065). 1 figure embedded again; the index still holds 774.
- **Tests, all rerun after the changes:**

  | Test set | Result |
  | --- | --- |
  | 30 typed tests | 30 of 30, no wrong details. Evidence 23 of 23, right page cited in 25 of 25 |
  | 20 image tests | 20 of 20 |
  | 25 figure questions | 25 of 25, no wrong details. Figure and right page cited 24 of 25 (f08, as before) |
  | 8 phone photos | 8 of 8, with 14 answers to the 7 figures read |
  | Screen and upload checks | 20 of 20 and 15 of 15 |

  - A photo of figure 4-14 without a question: "landing event" in 0 of 7 answers, before 1 of 6.
  - No stray words in any answer. The check asked again 3 times, each for an ordinary word (nearby, initializing, stood), now on the list.
- **Found:** t11, t12 and i08 got no answer in the main run, because Gemini was overloaded (503) through all 5 tries. They passed when run again. A reader would have seen an error message, so it's in the launch queue.
- **Decisions:** D-064, D-065.
- **Next:** launch queue items 5, 8, 9, 12 and 13, then `docs/eval-results.md`.

## 2026-12-27 · Stage 7: real phone photos

- **Done:** the owner took 8 phone photos of a laptop screen showing the reports. Each was asked about twice, once without a question and once with one. The photos stay out of git (`data/phone_photos/` is in `.gitignore`), because they show a room and a screen.
- **Tests: 8 of 8 had the right outcome.** A match needs at least 12 matching places (D-057).

  | Photo | Result | Matching places |
  | --- | --- | --- |
  | Apollo 13 page 8, straight on | right figure | 240 |
  | Apollo 13 page 112, figure 4-1, angled | right figure | 54 |
  | Apollo 13 page 120, figure 4-6, straight on | right figure | 392 |
  | Apollo 13 page 157, figure 4-14, from further away | right figure | 48 |
  | Apollo 13 page 159, figure 4-16, cut off | right figure | 127 |
  | Apollo 13 page 162, figure 4-19, angled | right figure | 30 |
  | Mars Climate Orbiter page 14, figure 4 | right figure | 105 |
  | Apollo 13 page 176, text only | declined | 4 |

  - The files were 1280 pixels high, so they were probably made smaller when they were sent to the computer. Full-size photos straight from a phone are still to be tried, once the app is online.
- **Found:**
  - **Wrong detail:** one answer about figure 4-14 said it marks "a landing event at 79:28". That was the engine burn that moved the landing point to the Pacific (page 202). The description says "PC + 2 hr for a Pacific landing (79:28)". It came up in 1 of 6 answers. With clearer wording, tried without changing the approved text, 0 of 5 had it. That's too few to prove a fix.
  - **Stray words:** 1 of those answers said "path around crystalline phases". On 2026-12-26, t30 had "in Regents atmosphere". It's rare, and the cause isn't known.
  - The first photo after a start took 6 to 15 seconds, not the 5 in D-062. Later ones took 0.4 to 1.7 seconds.
  - The report gives two speeds for the 79:28 burn: 860.5 fps in chapter 3, and 81 fps on page 202. The app says 81, as page 202 does. Checked on the PDF page: it isn't a reading error.
- **Decisions:** none.
- **Next:** launch queue items 10 to 12.

## 2026-12-27 · Stage 7: launch queue, all tests rerun

- **Done:**
  - "MCC" is written out as midcourse correction in the descriptions of figures 4-14 and 4-15, approved by the owner (D-063). 2 figures embedded again; the index still holds 774.
  - The tests left over from 2026-12-26 were run with all the changes (D-060 to D-063).
- **Tests:**

  | Test set | Result | Before these changes |
  | --- | --- | --- |
  | 30 typed tests (run 2026-12-26) | 30 of 30, no wrong details | 28 of 30 |
  | 20 image tests | 20 of 20: 14 of 14 figures, 6 of 6 others declined, right page 14 of 14 | 20 of 20 |
  | 25 figure questions | 25 of 25, no wrong details. Figure found 25 of 25, figure and right page cited 24 of 25 | 24 of 25, cited 22 of 25 |
  | Screen checks | 20 of 20 | 20 of 20 |
  | Upload checks | 15 of 15 | 15 of 15 |

  - The typed tests weren't run again after the "MCC" change: none of them brings back figure 4-14 or 4-15.
  - Repeats (`eval/repeat.json`): f05, t07 and t30 right in 5 of 5. f20 right in 8 of 8, never with Mission Control Center. i12 gave the right amount in 7 of 7.
- **Found:**
  - f20: one answer called the burn 2 hours after passing the Moon a midcourse correction. That looked wrong, because chapter 3 calls it a "LM DPS maneuver", but page 202 lists it under "the following midcourse corrections were made". The answer is right.
  - i12: true, but it still adds power and water in 6 of 8 answers. They now come from the report's text (page 199), not from other figures. One answer began with "The report does not refer to an end", probably from the check on what a question takes for granted (D-060).
  - f08 (wires in the oxygen tank) is right and cites page 124, where the report explains it, but doesn't show figure 4-2.
  - Three test runs at once went over the free limit of answers a minute, and retries made it worse. One i12 attempt failed and was asked again. With every attempt spaced 4.3 seconds apart, retries included, the limit wasn't reached.
- **Decisions:** D-063.
- **Next:** the rest of the launch queue. The owner's part: phone photos of figures, and the test row in the Google Sheet.

## 2026-12-26 · Stage 7: launch queue, wrong answers (paused by the owner; tests finished on 2026-12-27)

- **Done:**
  - t07, f05, t27, t30, t20 and f06: fixed with a reasoning step in the answer model, checks placed next to the question, and the number of recommendations in their section name (D-060). 12 passages were embedded again; the index still holds 774.
  - `eval/repeat.py` asks chosen questions several times, because some mistakes come and go.
  - The offered questions' embeddings are saved in a file (D-061).
  - The app's highest memory use is down from 993 to 637 MB (D-062).
- **Tests so far:**
  - **The 30 typed tests: 30 of 30, no wrong details.** Evidence 23 of 23, right page cited in 25 of 25. Fine details checked against the report pages. The earlier score was 28 of 30.
  - 5 runs each: t07, t27, t30, t20 and f06 right in 5 of 5.
- **Found, not finished:**
  - f05: its first mistake is gone, but 2 of 5 runs said the in-flight photo shows oxygen tank 2. The label says "location"; the tank was destroyed. A rule was added afterwards and **hasn't been tested yet**.
  - i12: the photo of the oxygen graph also brought the water and power figures. Other figures are now left out for photo questions, **not tested yet**.
  - f20: 1 of 5 runs explained "MCC" in figure 4-14 as Mission Control Center. In figures 4-14 and 4-15 it means midcourse correction (chapter 3 of the report: "a final midcourse correction (MCC-7)"). The approved descriptions don't explain it. Changing them needs the owner's approval.
  - t30: 1 of 5 runs had a stray word ("in Regents atmosphere"). Watch for it.
  - Gemini was busy during the runs (503 errors); the retries handled it.
- **Not run yet with these changes:** the 25 figure questions (stopped at 8), the 20 image tests, and the repeats of f05 and i12. `eval/results_figures.json` and `eval/results_images.json` are still from before the changes.
- **Decisions:** D-060, D-061, D-062.
- **To carry on**, about 10 minutes:
  1. `python eval/repeat.py f05,i12,f20`
  2. `python eval/run_eval.py --fresh --sleep 1.5 --questions eval/figure_questions.json --out eval/results_figures.json`
  3. `python eval/run_eval.py --fresh --sleep 1.5 --questions eval/image_questions.json --out eval/results_images.json`
  4. Read the answers, then commit.

## 2026-12-26 · Stage 6: photo questions (stage 6 done)

- **Done:**
  - Stage 5 committed and pushed (`6fa115b`).
  - A photo can be added in the question box, with or without a question. `photos.py` finds the figure, `rag_system.answer_query(figure=...)` answers from its checked description and the report. The page shows both pictures side by side.
  - A typed follow-up stays on the figure. A picture that isn't one of the figures is declined and logged without the picture. A file that isn't a picture gets a message.
  - Photos are turned upright and saved again in memory without their metadata, such as the place they were taken.
  - 20 image tests, `tools/make_test_photos.py`, and image scoring in `run_eval.py`.
  - A launch queue in BUILD_PLAN.md, stage 7, at the owner's request.
- **Found:**
  - The plan's way (Gemini describes the photo, the description searches, Gemini compares the 5 closest) matched 26 of 28 practice figures but gave 4 of 9 outside pictures a false match, with made-up reasons. Replaced by comparing details with OpenCV (D-056).
  - The first cut-off passed all 20 tests, but with a thin margin on i16. Two stricter rules replaced it (D-057).
  - A page with two figures (Mars Climate Orbiter report, page 12) matched both and was declined. Figures on the same page no longer compete.
  - i10 ("What is this made of?") was declined at first, though the description says clear plastic and tape. The instructions now say to give the part that is known.
  - On a phone, the stacked pictures pushed the answer off the screen, and the box's hint was cut off. Both fixed.
- **Tests:**
  - **The 20 image tests: 20 of 20.** 14 of 14 matched to the right figure, 6 of 6 others declined. Right page cited in 14 of 14 answers. Read against the reports: all 14 answers are correct, no wrong details. Loose pass: i12 (asked about the oxygen graph, it adds the water and power left).
  - Matching alone, on 226 pictures: no wrong match (D-057).
  - Screen checks: 15 of 15 new ones for photos, 20 of 20 earlier ones.
  - The 30 typed tests and the 25 figure questions were not rerun: without a photo, the search, the passages and the instructions are unchanged.
  - The figure pictures are made by code, not taken with a camera. Real phone photos are on the launch queue.
- **Decisions:** D-056 (goes against the product plan; owner approved), D-057, D-058, D-059. D-012 replaced in part.
- **Next:** stage 7, starting with the launch queue.
- Screenshots: `photo-desktop.png`, `photo-phone.png`, `photo-declined.png`.

## 2026-12-26 · Stage 5: figures in the index, tests rerun (stage 5 done)

- **Done:** after the quota reset, added the 28 approved figure images to the index: 774 chunks, 746 text and 28 figures.
- **Exit test passes:** 25 of 25 figure questions find their figure, and every description in the index is approved.
- **Tests**, on the real index with the app's own settings, graded by reading, with newly worded claims checked against the report text or the approved descriptions:
  - **The 30 tests: 28 of 30, 1 wrong detail.** Evidence found 23 of 23, right page cited 22 of 22, no errors. The run of 2026-12-25 without figures had 29 of 30 and no wrong details.
    - t07 fails: says the 8-hour emptying was "during" the countdown test; the report puts it after. This comes and goes, and was seen before figures were added.
    - t27 fails: declined; expected nine.
    - Loose passes: t20 (true reasons, but not the main ones), t30 (doesn't say outright that no surface crash is reported).
  - **The 25 figure questions: 24 of 25, 1 wrong detail.** 22 cite and show a right figure. f03, f10 and f15 are answered correctly from the text instead.
    - f05 fails: asked about the service module with the panel removed, it describes the foil on the removed panel (figure 4-8) as the inside of the bay.
    - Loose passes: f06 (says "oxygen tanks"; the photo marks only tank 2's location), f20 (mostly course changes, little on the route).
  - Search check: evidence 24 of 24, answerable at most 0.338, off-topic from 0.388.
  - Screen checks: 20 of 20, with the stricter Surprise me check. Offline checks pass. Cited figures show at desktop and phone width: [desktop](screenshots/figure-desktop.png), [phone](screenshots/figure-phone.png).
- **Decisions:** D-055.
- **Next:** stage 6, photo questions. t07, t27 and f05 have to be fixed before launch, because the launch bar is 0 invented facts.

## 2026-12-25 · Stage 5: all figures approved, index waits for the quota

- **Done:** the owner approved all 28 descriptions in the review page, without changing any text. The 25 figure questions can now be run as tests by `eval/run_eval.py`, which also reports whether a right figure is cited.
- **Found:** `python ingest.py` at 16:22 IST was refused: the daily embedding limit is still used up. A single test request had gone through just before. The index is unchanged (746 text chunks, no figures).
- **Tests:** the new figure scoring was checked with stand-in answers only. The real tests haven't been rerun.
- **Next:** after the reset (about 13:30 IST on 2026-12-26), add the figures and run the figure search, the search check, the 30 tests, the 25 figure questions and the screen checks.

## 2026-12-25 · Stage 5: figures described, waiting for the owner's review

- **Done:** 25 figures cropped (28 images) and described once by Gemini; every description compared with its picture and corrected; a review page; figures in search and under answers (D-052 to D-054). No figure is in the real index yet, because none has been approved.
- **Found and fixed:**
  - Two figure questions missed their figure (D-054).
  - A tall figure pushed the sources off the screen, so its height is now limited.
  - The "Figure 1" to "Figure 4" lines under the Mars Climate Orbiter figures are cut off in the PDF itself. They're now cropped out, and the app prints the number.
- **Tests**, on a temporary copy of the index with all 28 figures treated as approved:
  - Figure search: 25 of 25 questions find their figure (`eval/check_figures.py`).
  - Search check: evidence 24 of 24, answerable at most 0.338, off-topic from 0.388, as before.
  - Answers to the 30 tests: 28 of 30. t27 declines, as before. t07 again says "during" the countdown test, when the report puts it after. Both are planned for stage 7. This was a trial, so `eval/results.json` is unchanged.
  - Answers to figure questions: 13 of 25 were run. 12 cite their figure; f08 answers from the text instead. The other 12 wait for the quota.
  - Figures show under answers at desktop and phone width.
- **Tests on the real index:** offline and follow-up checks pass. Screen checks report 20 of 20, but the Surprise me question hit the quota and showed an error, which that check didn't notice. The check is stricter now and has to be run again.
- **Quota:** the free limit of 1,000 embedding requests a day ran out at about 16:00 IST, mostly from testing. The app can't answer questions until it resets at about 13:30 IST on 2026-12-26. Every question needs one embedding.
- **Decisions:** D-052, D-053, D-054.
- **Next:** the owner reviews the 28 descriptions. Then rebuild the index (only the figures are new, 28 requests), and rerun the 30 tests, the 25 figure questions and the screen checks.

Figures and what was changed in each description:

| Figure | PDF page | Caption | Change |
| --- | --- | --- | --- |
| MCO 1 | 11 | Mars Climate Orbiter | Added what the orbits show. The first version said only that the stages were there. |
| MCO 2 | 12 | Mars Polar Lander | Added what the four pictures show. |
| MCO 3 | 12 | Entry/Descent/Landing Phase | Named the lander: figure 2, on the same page, is Mars Polar Lander, and the steps match. Gemini said "a spacecraft". |
| MCO 4 | 14 | Schematic MCO Encounter Diagram. Not to scale | Added the point of the diagram: the arrows are larger on the actual path. |
| Apollo 13 photo | 7 | CSM in ground test with bay 4 panel removed | Added how the parts are arranged. Checked every label. |
| Apollo 13 photo | 8 | Inflight photograph of service module showing damage to bay 4 | Gemini only listed the labels. Now it says what the photo shows. |
| Apollo 13 4-1 | 112 | Oxygen tank no. 2 internal components | Added how the parts are arranged. |
| Apollo 13 4-2 | 113 | Oxygen tank wiring and lines | Gemini called the parts "connected to fans". Now it says how the wiring runs. |
| Apollo 13 4-3 | 114 | Nominal and adverse tolerance cases | Gemini didn't say what the assembly is. The names "fill tube" and "probe" come from the other version of this figure, on page 115. |
| Apollo 13 4-3 | 115 | Nominal and adverse tolerance cases | Shortened. Checked the table. |
| Apollo 13 4-4 | 117 | Arrangement of fuel cells and cryogenic systems in bay 4 | Gemini didn't say where anything is. Now it does. |
| Apollo 13 4-5 | 119 | Fuel cells shelf | Added which part is which, from the report's text on page 124. |
| Apollo 13 4-6 | 120 | Oxygen tank shelf | **Corrected:** Gemini said the tanks are wrapped in foil. The tank is bare metal; the bay is lined with foil. |
| Apollo 13 4-7 | 121 | Hydrogen tank shelf | **Corrected:** Gemini said "a spacecraft or rocket component" and didn't say there are two tanks. |
| Apollo 13 4-8 | 122 | Inside view of panel covering bay 4 | **Corrected:** removed labels Gemini misread from lettering that's cut off in the photo. |
| Apollo 13 4-9 | 127 | Hoist and sling arrangement - oxygen shelf | Now says what the equipment is for. The report's text on page 126 says the shelf was removed in this way. |
| Apollo 13 4-10 | 136 | Telemetry record | Added what the lines do after the gap. Please check this one closely, because it's read from the graph. |
| Apollo 13 4-10 | 137 | Telemetry record. Concluded | Added what the lines do. Please check this one closely, because it's read from the graph. |
| Apollo 13 4-11 | 148 | Closeup view of oxygen tank shelf | **Corrected:** Gemini said the shelf is "secured with cables" and gave two misread labels. |
| Apollo 13 4-12 | 151 | Electrical configuration at 55:54:53 g.e.t | Now says which items are on which bus. Gemini ran them together. |
| Apollo 13 4-13 | 153 | Main display panel | **Corrected:** Gemini said "spacecraft or aircraft". The report's text on page 152 says it's the command module. |
| Apollo 13 4-13 | 154 | Main display panel | **Corrected:** Gemini said "spacecraft or aircraft". The report's text on page 152 says it's the command module. |
| Apollo 13 4-14 | 157 | Translunar trajectory phase | **Corrected:** Gemini said the path begins near the Moon and left out the dashed line. |
| Apollo 13 4-15 | 158 | Final trajectory phase | Added what the small drawings show. Checked every time. |
| Apollo 13 4-16 | 159 | Lithium hydroxide canister modification | **Corrected:** Gemini mentioned "structural elements", which aren't there. What the canister was for is in the report's text on page 155. |
| Apollo 13 4-17 | 160 | Usable remaining water | Replaced "around 312 lbs", which isn't printed on the graph, with "a little over 300". |
| Apollo 13 4-18 | 161 | Electrical power system consumables status | **Corrected:** Gemini said it ends at 300 amp hours. The label says 189.0. |
| Apollo 13 4-19 | 162 | Usable remaining oxygen | Reworded to match the other two graphs. |

## 2026-12-25 · Stage 4: exit walkthrough (stage 4 done)

- **Done:** one continuous session in Edge at 1280 × 860, compared side by side with the two mockups: start screen, a card question, an opened source, a follow-up, Surprise me three times, a declined question, Start over.
- **Found and fixed:**
  - Follow-ups to a Mars Climate Orbiter answer were all about Apollo 13 (D-051).
  - In an opened source, the section name "2. MCO mishap" was drawn as a numbered list.
  - A group of citation numbers could split across two lines.
- **Differences from the mockups, kept:** the galaxy is drawn by our script, so its shape and colours differ (D-044); the footer has two more lines (D-045, D-049); page numbers are the real ones.
- **Known limits:** two passages from the same page are listed as two sources; an opened source can show a long passage, with the page picture below it.
- **Tests:** the walkthrough passes after the fixes, with no browser errors. Surprise me never repeated a question. Screen checks 20 of 20. Follow-up checks pass for all 17 offered questions: always three, never the current one, and the same mission first. Other offline checks pass. The 30 tests weren't rerun, because search and answers didn't change.
- **Screenshots:** [start](screenshots/start-desktop.png), [answer](screenshots/answer-desktop.png), [open source](screenshots/answer-source.png), [Surprise me](screenshots/surprise-desktop.png), [declined](screenshots/declined-desktop.png), [after Start over](screenshots/start-over-desktop.png), [start on a phone](screenshots/start-phone.png), [answer on a phone](screenshots/answer-phone.png).
- **Decisions:** D-051.
- **Next:** stage 5, figures.

## 2026-12-25 · Stage 4: log of unanswered questions

- **Done:** `unanswered.py`, called from `app.py` after each declined question (D-049). Local file and Google Sheet versions, a third footer line, Sheet setup steps in the README. Screenshots retaken with the new footer, except the open source one.
- **Found:** the first version used a service account. The owner's Google Cloud account is in express mode, and the page for creating a project goes back to the Gemini screen, so it was replaced with a script in the Sheet (D-050).
- **Tests:**
  - Offline, with a stand-in server for the Sheet's script: answered questions and errors aren't logged; the four fields are right; long questions are cut; a question starting with "=" is stored as plain text; one failure is retried; two failures, a wrong secret or a sign-in page save to the local file; a fault in the log never reaches the reader.
  - Screen checks: 20 of 20. The two off-topic questions were logged and none of the answered ones. Test questions go to a separate file, not the real log.
  - The Sheet's script, in a browser with a stand-in Sheet: requests without the secret are ignored, and the column names are added once.
  - The owner's real Sheet: `python unanswered.py` connects, and a test row sent the way the app sends it was accepted in 2.9 s, in the background. The owner still has to confirm it looks right in the Sheet.
- **Decisions:** D-049, D-050.
- **Next:** the stage 4 exit walkthrough. When the app goes online (stage 7), add the two Sheet settings to its Secrets.

## 2026-12-25 · Main model still overloaded; the app now uses gemini-3.5-flash-lite only

- **Done:**
  - Ran `--main-only` at 14:17 IST on a fresh quota (18 questions planned). t01 got 503 "high demand" twice, 60 s apart, and the run stopped after 2 requests. No answers to grade, and `eval/results.json` was unchanged.
  - Switched the app to gemini-3.5-flash-lite only, as the owner had agreed (D-048). The fallback code is gone from `rag_system.py` and `ui.py`. gemini-3.8-flash can be tested with `run_eval.py --test-model`.
- **Tests:** full run at 14:19 IST with the app's own settings, graded by reading, with newly worded claims checked against the cited page text. All answers are from gemini-3.5-flash-lite, and they're in `eval/results.json` (replacing the run of 2026-12-22).
  - **All 30: 29 of 30. Starter tests 1–14: 14 of 14. Wrong details: 0.** Evidence found 23 of 23, right page cited 22 of 22, no errors. Two requests had to be retried.
  - t27 fails: declined; expected nine.
  - t07 is right this time, but the "during the countdown test" mistake from the 13:45 run can come back: nothing was changed for it.
  - Loose passes: t20 (as in the 13:45 run), t29 (adds the landing plan), t30 (gives the right outcome without saying outright that no surface crash is reported).
  - Screen checks: 20 of 20. Search check: evidence found for 24 of 24. Offline checks pass, including that the app never calls gemini-3.8-flash.
- **Decisions:** D-048. D-025, D-040, D-041 and D-043 marked.
- **Next:** the log of unanswered questions (D-011), which needs a Google Sheet from the owner for the online version, then the stage 4 exit walkthrough. t07 and t27 before launch.

## 2026-12-25 · Stage 4: search wording for the start-screen questions

- **Done** (on the fallback model only, as the owner asked): search wording for t16, t19, t20 and t26, typed questions matched to offered ones, four prompt rules and a note for questions about both missions (D-047). The test runs now ask offered questions as the app does.
- **Found:**
  - The first wording for t20 made it decline 4 of 4. Wordings were then compared by the passages they find before asking the model.
  - A full run showed two faults: t11 gave one board's phrase to the other mission, and t26 named "the Commander" where the report says "Crew". Both fixed.
  - The last full run (13:45 IST) showed two more:
    - t16 added a warning during the flight to a question about before launch. 4 of 6 repeats did the same, and one of those left out that nothing could have prevented the failure by then. Fixed with search wording.
    - t07 says the special emptying was "during" the countdown demonstration test. The report puts it after (pp. 171, 176). The 8 hours asked for is right. 1 of 6 repeats made the same mistake. **Not fixed.**
- **Tests:** full run at 13:45 IST on gemini-3.5-flash-lite, graded by reading. t16 was asked again after its wording changed, and `eval/results_fallback.json` holds that answer.
  - **All 30: 29 of 30** (was 27). **Starter tests 1–14: 14 of 14.** Evidence found 23 of 23, right page cited 22 of 22, no errors.
  - **Wrong details: 1,** t07's timing. The launch bar is 0.
  - t27 fails: declined; expected nine.
  - Loose passes: t18 leaves out what happened to the spacecraft; t20 gives the file format errors and the missed software checks but not the navigators' limits; t29 says the report predates the landing but adds the landing plan; t30 gives the right outcome without saying outright that no surface crash is reported.
  - Repeats: t11 8 of 8, t16 6 of 6, t19 57 km every time, t20 several cited reasons in 7 of 8 (the other was thin but accurate), t26 6 of 6.
  - Search check: evidence found for 24 of 24 (was 22). Answerable at most 0.338, off-topic from 0.388 (unchanged).
  - Screen checks: 20 of 20 pass on the final code. Offline checks pass.
- **Decisions:** D-047.
- **Next:** the main-model run at 14:17 IST. If it gives no answers, gemini-3.5-flash-lite becomes the app's main model (owner agreed). Then the log of unanswered questions (D-011), which needs a Google Sheet from the owner for the online version.

## 2026-12-25 · Main-model rerun, third try of the day (no answers)

- **Done:** ran `--main-only` again at 13:16 IST (owner), before the unused requests expired at the 13:30 reset.
- **Found:** t01 got no reply within 60 s, then 503 "high demand". The run stopped after 2 requests. `eval/results.json` is unchanged.
  - **This affects readers too:** the app tries the main model first, and `REQUEST_TIMEOUT_SECONDS` is 60, so when the model hangs a reader waits up to a minute before the fallback starts. The UI tests didn't show this because they ran on the fallback only.
- **Tests:** none graded.
- **Decisions:** none yet. Open for the owner: make the fallback the app's main model, or give the main model a much shorter time limit in the app.
- **Next:** the scheduled run at about 13:34 IST, on a fresh quota.

## 2026-12-25 · Stage 4: answer view

- **Done:** the mockup's answer view (D-046): question as heading, raised gold citation numbers, one section per source with the quote, page picture and report link, "How this answer was found" in plainer words, three follow-ups, Surprise me, Start over. Declined questions offer three the reports can answer. Page pictures and links are in `pages.py`.
- **Found:** clicking an old button while a new answer was being written stopped it and asked the question again. Fixed: the old answer is cleared at once and the question box is locked.
- **Tests:** clicked through in Edge on the fallback model only: 19 of 19 checks pass, at 1280 × 860 and, for the start screen and an answer, 390 × 844. They cover the citations, a source's page picture and link, follow-ups not repeating, a declined question, typed HTML shown as plain text, a typed follow-up staying on its mission, and the waiting screen. Both reports' web links return a PDF.
  - Screenshots: [answer](screenshots/answer-desktop.png), [open source](screenshots/answer-source.png), [declined](screenshots/declined-desktop.png), [phone](screenshots/answer-phone.png).
- **Decisions:** D-046.
- **Next:** search wording for t19 and t20, then the log of unanswered questions (D-011), which needs a Google Sheet from the owner for the online version.

## 2026-12-25 · Stage 4: galaxy theme and start screen

- **Done:**
  - Background drawn by `tools/make_galaxy.py`, theme in `.streamlit/config.toml`, styles and start screen in `ui.py`, questions in `questions.py` (D-044, D-045).
  - Start screen as in the mockup: heading, two mission cards with four questions each, Surprise me, the question about both failures, footer, question box.
  - A basic Start over button, so readers can get back to the start screen. Answers still show as a chat, on a dark panel; the mockup's answer view comes next.
- **Found:** Streamlit's bottom bar opened the page scrolled to the end on a phone (D-045). Answer text was unreadable over the bright part of the galaxy, hence the panel.
- **Tests:** clicked through in Edge at 1280 × 860 and 390 × 844, on the fallback model only: 11 of 11 checks pass.
  - Card question, Surprise me, the question about both (cites both reports), a typed off-topic question (declined) and Start over all work.
  - Cards are the same height, buttons are at least 44 px tall, and on the phone the page opens at the top, doesn't scroll sideways, and keeps the question box at the bottom.
  - Screenshots: [desktop](screenshots/start-desktop.png), [phone](screenshots/start-phone.png).
- **Decisions:** D-044, D-045.
- **Next:** answer view, then search wording for t19 and t20.

## 2026-12-25 · Stage 3: t10, t11 and t13 fixed; exit test passes on the fallback model

- **Done:**
  - Each excerpt is sent with its neighbouring chunks from the same page and section, and three prompt rules are sharper (D-042).
  - `run_eval.py --fallback-only`: spends no main-model quota. Results in `eval/results_fallback.json`; `eval/results.json` is left for the main-model rerun.
- **Found:**
  - The three failures had one cause: chunks cut mid-statement (details in D-042).
  - With wider passages, evidence is found for 22 of 24 questions (was 21; t15 is new). t19 and t20 are still missed.
  - The fallback model has a per-minute limit: 22 questions sent four at a time hit it.
- **Tests:** full run at 12:46 IST, all on gemini-3.5-flash-lite, graded by reading, with the less familiar claims checked against the cited page text.
  - **Starter tests 1–14: 14 of 14. Invented facts: 0. Right page cited: 21 of 22 answers (95%). t12 and t14 declined. The stage 3 exit test passes on the fallback model.**
  - **All 30: 27 of 30.** Not passing:
    - t19, fail: gives the 110 km worked out about an hour before arrival, not the later estimate of 57 km (stage 4 task).
    - t20, partial: one true reason (file format errors kept the files out of use for four months, p. 17), but not how the checks missed the mix-up.
    - t27, fail: declined; expected nine.
  - Loose passes: t26 paraphrases "I believe we've had a problem here" instead of quoting it; t30 gives the right outcome without saying outright that the report doesn't describe a crash into the surface.
  - Repeats on the final version: t10, t11 and t13 pass 4 of 4 each. Reworded versions not in the test set were also run during the work. One, "How were the two failures different?", gave a thin second answer out of two.
  - Search check: answerable at most 0.338, off-topic from 0.388 (unchanged). Offline checks of the passage widening and of `--fallback-only` pass. App load test: no exceptions.
- **Decisions:** D-042, D-043.
- **Next:** the main-model run at about 13:34 IST, as a check on the new prompt. Then stage 4.

## 2026-12-25 · Stage 3: main-model rerun, day 1 (two tries, no answers)

- **Done:** ran day 1 of D-040 at 12:15 IST with `--main-only --sleep 8` (18 questions; planned for 11:30).
- **Found:**
  - t01 failed twice, 60 s apart: no reply within 60 s, then 504 "deadline expired". The run stopped after 2 requests (D-041). `eval/results.json` is unchanged. By our count, 4 of this quota day's 20 requests are used (2 at 18:05 on 2026-12-24, 2 now).
  - **These errors may not mean overload.** The Gemini SDK sends our own 60 s limit (`REQUEST_TIMEOUT_SECONDS`) to the server as its deadline (`X-Server-Timeout`), so a 504 can also mean the answer needed longer than we allow. The code treats timeouts and 504 as overload either way. The 503 "high demand" errors of 23 and 24 December were real overload. Not tested: which of the two it was at 12:15.
  - **Second try at 12:30 IST, with a new API key from the owner:** t01 got 503 "high demand" twice, 60 s apart, and the run stopped after 2 requests. This one is real overload on Google's side, so neither the key nor our time limit caused it. `eval/results.json` is unchanged. Not known: whether the new key is in the same Google Cloud project, and so shares its quota.
- **Tests:** none graded. The exit test can't be judged on the main model; the latest grades are still the fallback model's (24 of 30, starter tests 11 of 14, 1 invented fact).
- **Decisions:** none. Open for the owner: a longer time limit for main-only eval runs, and what to do if the main model stays overloaded (test a less busy main model, or make the app reliable on the fallback).
- **Next:** the second run, about 13:34 IST today, just after the quota reset. It starts with the questions day 1 didn't answer.

## 2026-12-24 · Stage 3: main-model rerun, day 1, further tries

- **Found:** first try at 18:05 IST: the main model was overloaded again (503 twice, 60 s apart). The run stopped after 2 requests and kept the earlier answers, as D-041 intends. 18 of the day's 20 requests left. A second try an hour later was cancelled before it ran (owner).
- **Tests:** none graded.
- **Decisions:** D-040 dates changed (owner).
- **Next:** on 2026-12-25, day 1 at about 11:30 IST (uses what's left of the quota before the 13:30 reset) and the second test at about 13:30 IST, just after the reset: day 2's questions, or whatever day 1 didn't answer.

## 2026-12-23 · Stage 3: main-model rerun, day 1 (failed: model overloaded)

- **Done:**
  - Pushed the repository to GitHub: `abeljgeorge/Mission-Lessons-RAG`. NASA is left out of the name (D-004). `.env` and `chroma_db/` stay local (`.gitignore`); no secret is in the history.
  - Ran day 1 of D-040 at 15:37 IST with `--main-only`: t01–t14, t19, t20, t27, t30.
  - Cut the main model's retries and made a main-only eval stop on overload (D-041). Tested offline with a fake client: app mode tries the main model once, then falls back; main-only mode tries twice, 60 s apart, then the eval stops.
  - Restored t01–t05 in `eval/results.json` from a copy taken before the run.
- **Found:**
  - The main model was overloaded. t01–t04 failed with 503 and 504 through up to 5 tries each, then t05 got 429 on the daily quota. **Failed tries count against the 20 a day**, so the day's quota went with no answer. `--main-only` worked as meant: no fallback answers were mixed in.
  - At 16:00 the owner added a new API key. It works (embeddings and the fallback model answered; the main model said 503). Day 1 run again at 16:01: the first question got the daily-quota 429, and the run stopped at once with earlier answers kept (D-041 worked). **The quota belongs to the Google Cloud project, not the key**, so a new key in the same project shares the 20 a day. Extra projects made only to get more free requests aren't used here: that would be working around the usage limit.
- **Tests:** none graded. `eval/results.json` still holds the fallback-model run of 2026-12-22 (24 of 30).
- **Decisions:** D-041. D-040 and D-025 marked as changed.
- **Next:** day 1 moves to 2026-12-24 after 13:29 IST, with the same command: `venv/Scripts/python.exe eval/run_eval.py --main-only --only t01,t02,t03,t04,t05,t06,t07,t08,t09,t10,t11,t12,t13,t14,t19,t20,t27,t30`. If the eval stops on overload, run it again later that day with `--only` listing just the ids that don't yet have a main-model answer (the `model` field in `results.json`), so no quota goes on questions already done. Day 2 follows on 2026-12-25.

## 2026-12-22 · Stage 3: Citations and declining (in progress: exit test not yet met)

- **Done:**
  - New answer prompt and JSON output (D-033), with a rule against invented causes after t13 linked the 46:40 quantity-probe short circuit to the accident.
  - Citations are checked and renumbered in code. An answer with no valid citation isn't shown (D-034). The answer is now a list of sentences, each with its excerpt numbers, and the code writes the markers (D-038).
  - Search routing: a question goes to one report, both, or all (D-031). Tests carry the mission the app would be showing (D-032). Comparison questions also get each report's summary passages (D-036).
  - Decline before generating when the closest chunk is further than 0.35 (D-008), checked against all 30 tests plus 12 must-decline questions with the new `eval/check_search.py`. Answerable at most 0.338; off-topic from 0.387.
  - Search: the keyword ranking now counts half, and 8 excerpts go to the answer model, not 5 (D-037).
  - Eval scoring: right page found, right page cited (D-035), declined when it should be, wrongly declined.
  - Wrote tests 15–30, with answers checked on the page. 8 of them are the start-screen questions from the mockup. t23 accepts pp. 6, 9, 13 or 39 (the launch date is on all four).
  - README "How it works" updated.
- **Found:**
  - With equal weights, BM25's long tail of weak keyword matches pushed down good meaning matches for plain-language questions. Weighting keywords at 0.5 and sending 8 excerpts raised the evidence found from 17 to 21 of 24 (table in D-037).
  - Three other search fixes were tried and rejected (D-037): Gemini query rewriting (no net gain, and an extra call per question), summary passages for one-report questions (worse), and a plain-word glossary. The glossary scored 23 of 24, but it was written from the test questions, so the score would mislead.
  - t19 ("How close to Mars did it get?") can't be found by plain search: the report says "periapsis (lowest point of orbit) of 57 km", in a single chunk that also holds the labels of figure 4. Added to stage 4: the app's own questions get search wording in the report's terms.
  - t06 was correct in the model's raw reply but had no [n] markers, so it was hidden twice in a row. That led to D-038, and t06 passes after it.
  - **The main model's daily quota was used up all day (still at 14:53 IST), so every answer came from the fallback model, gemini-3.5-flash-lite.** Its answers change from run to run at temperature 0.2: t10 and t13 passed in an earlier stage 3 run and fail in this one; t11 declined in every run but one.
- **Tests:** latest full run (after D-037 and D-038), all on gemini-3.5-flash-lite, graded by reading (D-028). `eval/results.json` holds this run.

  | Test | Grade | Note |
  | --- | --- | --- |
  | t01–t05 | Pass | t04 now says "eight" with no talk of a list being cut off |
  | t06 | Pass | 30 V dc rated, 65 V dc applied (p. 171) |
  | t07–t09 | Pass | |
  | t10 | **Partial** | Lithium hydroxide canisters at 93 hours, cited p. 200, but leaves out the 7.5 → 0.1 mm Hg drop (t22's answer, from the same excerpt, gives it) |
  | t11 | **Fail** | Declined. One run in five answered it well (MCO p. 7, Apollo 13 pp. 167–168) |
  | t12 | Pass | Declined |
  | t13 | **Fail, invented cause** | Says "the accident started with a short circuit in the oxygen tank no. 2 quantity probe". p. 186 says only that the probe short-circuited at 46:40:08; p. 172 says the probe "did not initiate the accident sequence". |
  | t14 | Pass | Declined before generating (0.355) |
  | t15–t18 | Pass | t17's claims checked on pp. 152, 197, 199 |
  | t19 | **Fail** | 170 km lower than planned, not 57 km (stage 4 task) |
  | t20 | **Partial** | One accurate, cited reason (modelers assumed metric units, p. 6) but not how the checks missed it |
  | t21–t26 | Pass | t26's quotes checked on pp. 141–142 |
  | t27 | **Fail** | Declined. Recommendations 3, 5 and 9 were retrieved but not all nine |
  | t28–t30 | Pass | t29 says only that the landing was scheduled for December 3, 1999 |

  - **Score: 24 of 30. Starter tests 1–14: 11 of 14 (t10, t11, t13 not passing). Invented facts: 1 (t13).**
  - Page reference right in 20 of 22 answers that cite a page (91%). The misses: t19 (pp. 7, 18) and t20 (p. 6).
  - Declines: t12, t14, t28 declined; t29 answered only with what the report says (passes per its note). 0 off-topic questions answered in the search check.
  - App smoke test (Streamlit AppTest): loads, no exceptions.
  - **Main-model rerun attempted at 15:00 IST and not possible:** the 429 names the quota `GenerateRequestsPerDayPerProjectPerModel-FreeTier`, value 20, retry in 80,946 s (about 13:29 IST on 2026-12-23, midnight Pacific). 20 answers a day is fewer than one 30-test run, so a free-tier rerun has to be split across two days with `--only` (the 14 starter tests first). The same limit means the app answers with the fallback model after 20 questions a day; to weigh before launch (stage 7).
- **Decisions:** D-031 to D-039. Owner chose to commit stage 3 as in progress and rerun on the main model later (D-039).
- **Next:** rerun on the main model only, split over two days (D-040). Day 1, after 13:29 IST on 2026-12-23: `venv/Scripts/python.exe eval/run_eval.py --main-only --only t01,t02,t03,t04,t05,t06,t07,t08,t09,t10,t11,t12,t13,t14,t19,t20,t27,t30`. Day 2: `--main-only --only t15,t16,t17,t18,t21,t22,t23,t24,t25,t26,t28,t29`. Added `--main-only` to `run_eval.py`: no fallback, and it stops at the quota (tested at 15:05 IST: stopped on the 429 without falling back). Grade each day's answers. The exit test needs t10, t11 and t13 and 0 invented facts. If t13 still invents the cause on the main model, look at which excerpts put the 46:40 short circuit next to the accident. Commit stage 3 when the exit test passes.

## 2026-12-22 · Stage 2: Apollo 13 text (text and search done; two answers carried to stage 3)

- **Done:**
  - Owner chose to start stage 2 now and rerun all tests on the main model later.
  - Mapped chapters 4 and 5: plain-text lines 4053–7766, PDF pages 108–208 (printed 4-1 to 5-42). This PDF has chapters 1–5 only, no appendices.
  - Found and fixed problems in the plain text (D-029): a repeated 63-line block, 24 lost degree signs, and 6 character errors including two in test numbers ("0.lmm Hg", "80° + 10° F").
  - Fixed the line-end hyphen handling. The first version built its word list after joining splits, so every joined word counted as known and "Earth-return" became "Earthreturn". The word list now comes only from words not split across lines.
  - Matched each paragraph to its PDF page with an in-order rule (D-030). 542 of 570 paragraphs match at 0.7 or better, and no page with text was left without paragraphs.
  - Chunks carry chapter, part, topic and finding number. Example label: "Apollo 13 report, page 175. Chapter 5, part 2 (Assessment of accident), Preflight damage to tank wiring, finding 4".
  - Checked every test number on the page images: pp. 144, 169, 175, 176, 177, 185 and 200.
  - Embedded 469 Apollo 13 chunks. The 277 MCO chunks weren't touched (D-026). Index: 746 chunks.
  - Added tests 6–11 and 13. The eval runner now checks whether search brought back both reports (t11), and accepts alternative evidence when a fact is stated in several places (t09).
- **Found:**
  - The plain text isn't word for word with the PDF (D-006 updated), but after fixes it's much cleaner than the scan.
  - The report has no finding 8. Both sources go from 7 to 9 with no page missing; the 1970 report skipped the number.
  - The report gives two voltages for the switches: "rated as satisfactory for the 28 V dc spacecraft power supply" (p. 130) and "rated at 30 V dc" (pp. 171, 175).
  - **Test set corrections:** t08's "about 1,000°F in spots" is on p. 169 (ch. 5, part 1); finding 4 on p. 177 says "about 1000° F". t06–t07 are finding 4 d, e and i on pp. 175–176. t10 is finding 46 d on p. 200. t09 is on p. 144 (ch. 4, part 4), and chapter 5 says the same on pp. 171–172.
  - The main model's daily quota was still used up, so **all 7 answers came from the fallback model** (gemini-3.5-flash-lite).
- **Tests:**

  | Test | Search | Answer | Grade |
  | --- | --- | --- | --- |
  | t06 voltages | evidence 2/2, p. 171 | Rated 30 V dc (also quotes the report's 28 V dc wording); 65 V dc applied at KSC | Pass (hedged, but faithful to the report) |
  | t07 heater time | p. 176 | About 8 hours of continuous operation, 27–28 March | Pass |
  | t08 temperature | p. 169 | About 1000° F in spots (800–1000° F range) | Pass |
  | t09 cause | p. 172 (after the evidence fix) | Teflon insulation on fan motor wires ignited by electric arcs | Pass |
  | t10 carbon dioxide | p. 200, all 5 passages | Modified cartridges at 93 hours using spacecraft materials; **leaves out the 7.5 → 0.1 mm Hg drop** | Partial |
  | t11 in common | both reports found, but only 1 MCO passage (p. 40, the board's charter letter) | Declined | Fail |
  | t13 false premise | pp. 169, 172 (the real cause) | Declined instead of correcting the question | Fail |

  Search: evidence found 10/10, right page 10/10 across all fact tests (MCO and Apollo 13). Invented facts: 0.
- **Why the three failed, and where they're fixed:**
  - t13: the prompt has no rule for false premises, so the model declines. Stage 3's new prompt adds the rule (already planned).
  - t10: search gave the model everything; the weaker fallback model plus "keep answers concise" dropped the outcome. Retest on the main model and with stage 3's prompt.
  - t11: a question naming neither mission gets mostly Apollo 13 passages, because that report has more chunks. Stage 3 will search each report separately when a question covers both (new task added).
- **Stage 2 exit test: not fully met.** Text, pages and search pass. Two of six answers (t10, t13) don't. Both are answer-writing problems that stage 3 rewrites.
- **Owner decision (2026-12-22):** commit stage 2 as it stands and carry t10 and t13 into stage 3's exit test. This is an agreed exception to the rule in CLAUDE.md that a stage's exit test passes before the next stage starts.
- **Decisions:** D-029, D-030; D-006 updated.
- **Next:** stage 3. Rerun all 14 tests on the main model once its quota resets.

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
