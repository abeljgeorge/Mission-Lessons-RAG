# Mission Lessons Assistant

RAG app that answers questions about the Apollo 13 and Mars Climate Orbiter failures from the official investigation reports, citing page and figure. Streamlit + ChromaDB + Gemini.

## Documentation is required

Everything we do must be documented. In every session that changes code, data or tests:

- Add an entry to `docs/BUILD_LOG.md`: what was done, what was found, test results, decisions made.
- Add every decision to `docs/DECISIONS.md` with its reason and the alternatives considered. Never delete entries; mark replaced ones.
- Tick off tasks and update the status table in `docs/BUILD_PLAN.md`.
- The product plan in `docs/product-plan.md` is the source of truth for scope. If work goes against it, record that as a decision first.

## Rules from the product plan

- Answers come only from the reports. If evidence is weak, decline: "I couldn't find that in the reports".
- Never write "according to NASA". Name the report and page. No NASA logos or NASA in the product name.
- Don't identify people in photos. No engineering or safety advice. Keep a factual tone.
- Describe each figure with Gemini once, save it, and review it by hand before indexing.
- Finish each stage's exit test before starting the next stage.
