# Mission Lessons Assistant

Explains why two space missions failed, Apollo 13 (1970) and Mars Climate Orbiter (1999). It answers only from the official investigation reports and shows the page or figure behind each answer. If the reports don't have the answer, it says so.

**Try it:** [mission-les-sons-rag.streamlit.app](https://mission-les-sons-rag.streamlit.app/). If it's asleep, wake it with the button on the page.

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

### Log of unanswered questions (optional)

Questions the app can't answer are saved, without names, to `logs/unanswered.jsonl`. To save them to a private Google Sheet instead:

1. Create a blank Google Sheet. In it, open **Extensions > Apps Script**.
2. Replace everything in the editor with [tools/unanswered_sheet.gs](tools/unanswered_sheet.gs). Put a long random secret in place of `put-your-secret-here`, then save.
3. Choose **Deploy > New deployment**, and pick **Web app** as the type. Set **Execute as** to **Me** and **Who has access** to **Anyone**, then click **Deploy** and allow access to the Sheet. Requests without the secret are ignored.
4. Copy the web app address, which ends in `/exec`. Create `.streamlit/secrets.toml` (git ignores it):

   ```toml
   UNANSWERED_LOG_URL = "the web app address"
   UNANSWERED_LOG_SECRET = "the same secret as in the script"
   ```

5. Run `python unanswered.py`. It checks the connection and adds the column names.

On Streamlit Community Cloud, put the same two settings in the app's Secrets.

## Run

```powershell
python ingest.py        # build or update the index from data/ (resumes after a quota stop)
streamlit run app.py    # the web app
streamlit run tools/review_figures.py   # check and approve figure descriptions, then run ingest.py
python tools/save_figure_details.py     # after changing a figure's picture: speeds up the first photo
python rag_system.py    # questions in the terminal
python eval/run_eval.py # run the test set
```

## How it works

Report text is split into chunks that each stay on one page and keep their report, page and section. Chunks are embedded with Gemini and stored in ChromaDB. A question is ranked against every chunk two ways, by meaning (embeddings) and by shared keywords (BM25), and the two rankings are combined, with meaning counting double. Questions about both missions get passages from each report. If even the closest chunk is a weak match, the app declines without asking Gemini. Otherwise Gemini writes an answer from the top 8 chunks only, each read with the text just around it on the same page. It cites report and page, and each citation is checked against those passages. Each figure has a description written by Gemini and checked by a person, in the same index. A figure that an answer cites is shown under it.

You can also add a photo or screenshot of a figure. The app compares its small details with every figure (OpenCV), so it works on angled, cropped or blurred copies. If it's a copy of one, the answer comes from that figure's checked description and the report. If not, the app says so. The photo isn't saved or sent to Gemini.

## Documentation

- [Case study](docs/case-study.md): the problem, the decisions, and what was learned
- [Product plan](docs/product-plan.md): what it does and doesn't do
- [Build plan](docs/BUILD_PLAN.md): stages, tasks and tests
- [Decisions](docs/DECISIONS.md): every decision and why
- [Put it online](docs/DEPLOY.md): steps for Streamlit Community Cloud
- [Build log](docs/BUILD_LOG.md): what was done in each session
- [Test results](docs/eval-results.md): 50 tests, every miss and what the results don't show

## Licence

Code: MIT, see [LICENSE](LICENSE). The reports and figures are NASA material. The galaxy background is drawn by [tools/make_galaxy.py](tools/make_galaxy.py). The font, Schibsted Grotesk, is under the [SIL Open Font License](static/fonts/OFL.txt).
