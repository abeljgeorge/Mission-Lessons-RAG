# Mission Lessons Assistant

Explains why two space missions failed, Apollo 13 (1970) and Mars Climate Orbiter (1999). It answers only from the official investigation reports and shows the page or figure behind each answer. If the reports don't have the answer, it says so.

**Status:** in development. See [docs/BUILD_PLAN.md](docs/BUILD_PLAN.md) for the current stage.

## Sources

- [Report of Apollo 13 Review Board](https://ntrs.nasa.gov/api/citations/20170000913/downloads/20170000913.pdf), June 1970, and NASA's [plain-text version](https://nssdc.gsfc.nasa.gov/planetary/lunar/apollo_13_review_board.txt)
- [Mars Climate Orbiter Mishap Investigation Board, Phase I Report](https://llis.nasa.gov/llis_lib/pdf/1009464main1_0641-mr.pdf), November 1999

Includes NASA source material. NASA hasn't reviewed or endorsed this app.

## Set up

Needs Python 3.11 or later and a [Gemini API key](https://aistudio.google.com/apikey).

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create a file called `.env` in the project folder:

```
GEMINI_API_KEY=your-key-here
```

## Run

```powershell
python ingest.py        # build or update the index from data/ (resumes after a quota stop)
streamlit run app.py    # the web app
python rag_system.py    # questions in the terminal
python eval/run_eval.py # run the test set
```

## How it works

Report text is split into chunks that each stay on one page and keep their report, page and section. Chunks are embedded with Gemini and stored in ChromaDB. A question is ranked against every chunk two ways, by meaning (embeddings) and by shared keywords (BM25), and the two rankings are combined, with meaning counting double. Questions about both missions get passages from each report. If even the closest chunk is a weak match, the app declines without asking Gemini. Otherwise Gemini writes an answer from the top 8 chunks only, each read with the text just around it on the same page. It cites report and page, and each citation is checked against those passages. Photos of figures are described by Gemini first, so they use the same search.

## Documentation

- [Product plan](docs/product-plan.md): what it does and doesn't do
- [Build plan](docs/BUILD_PLAN.md): stages, tasks and tests
- [Decisions](docs/DECISIONS.md): every decision and why
- [Build log](docs/BUILD_LOG.md): what was done in each session

## Licence

Code: MIT, see [LICENSE](LICENSE). The reports and figures are NASA material. The galaxy background is drawn by [tools/make_galaxy.py](tools/make_galaxy.py). The font, Schibsted Grotesk, is under the [SIL Open Font License](static/fonts/OFL.txt).
