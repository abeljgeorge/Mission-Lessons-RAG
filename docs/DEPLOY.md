# Put the app online

Steps for Streamlit Community Cloud, which is free. Button names are from Streamlit's documentation, read on 27 December 2026.

## Before you start

Have these open on your computer. Don't paste them into chats, emails or GitHub.

- `.env`, for the Gemini key
- `.streamlit/secrets.toml`, for the two Google Sheet settings

## 1. Sign in and connect GitHub

1. Go to [share.streamlit.io](https://share.streamlit.io) and click **Continue to sign-in**, then **Continue with GitHub**.
2. Sign in with the GitHub account that owns the repo, fill in the short form and click **Continue**.
3. A warning sign next to **Workspaces** (top left) is normal. Click **Workspaces**, then **Connect GitHub account**, then **Authorize streamlit**.

## 2. Create the app

1. Click **Create app** (top right), then **Yup, I have an app**.
2. Fill in:

   | Field | Value |
   | --- | --- |
   | Repository | `abeljgeorge/Mission-Lessons-RAG` |
   | Branch | `main` |
   | Main file path | `app.py` |
   | App URL | a name you like, for example `mission-lessons`. Don't use "NASA" in it |

3. Click **Advanced settings**. Do this before you deploy:
   - **Python version:** choose **3.14**, the version the app was tested on. If it isn't listed, choose the newest one from 3.12 up. It can't be changed later without deleting the app and creating it again.
   - **Secrets:** paste the three lines below, with your own values between the quotes.

   ```toml
   GEMINI_API_KEY = "the key from .env"
   UNANSWERED_LOG_URL = "copy from .streamlit/secrets.toml"
   UNANSWERED_LOG_SECRET = "copy from .streamlit/secrets.toml"
   ```

   The quotes are needed, even though `.env` doesn't have them.

4. Click **Save**, then **Deploy**. The first start takes a few minutes, because everything is installed.

## 3. Check that it works

- [ ] The start screen shows the galaxy, two mission cards and the question box.
- [ ] A card question gets an answer with numbered sources, and a source opens with a picture of its page.
- [ ] "What is the capital of France?" is declined, and appears as a new row in your Google Sheet within a minute.
- [ ] A photo taken with your phone, sent straight from the phone, matches its figure. For example, open page 159 of the Apollo 13 report on a screen and photograph the figure.
- [ ] The page works on your phone.

## If something goes wrong

Open the app while signed in and click **Manage app** (bottom right) to see the log. Only people who can edit the repo see it.

| What you see | What to do |
| --- | --- |
| "GEMINI_API_KEY is not set" | Fix it in Secrets: **Manage app**, the three-dot menu, **Settings**, **Secrets**, then **Save** |
| "The report index hasn't been built yet" | The `chroma_db` folder is missing on GitHub |
| No new row in the Google Sheet | Check the two Sheet settings in Secrets. The log says why a row couldn't be saved, without showing the address |
| The app stops, or says it's over its limits | It ran out of memory. Reboot it from **Manage app**, and note what you were doing |
| An error while installing | Copy the last lines of the log |

Read what you copy from the log before sharing it, and leave out keys and addresses.

## Good to know

- **Anyone can open it.** An app from a public repo is public. To limit it, go to **Settings**, **Sharing**.
- **All visitors share your free Gemini limits:** about 15 answers a minute and 500 a day. After that, visitors see a message to come back the next day. The count starts again at about 13:30 Indian time. **Test runs on your computer use the same 500**, so a long test run can stop the live app for the rest of the day.
- **It sleeps after 12 hours without visitors.** Anyone can wake it with **Yes, get this app back up!**
- **It updates by itself.** A push to `main` changes the live app, usually within minutes.

## Update the search index

The app reads the index in `chroma_db/` from GitHub (D-068). It only has to be sent again after `python ingest.py` has changed it.

Using the app on your own computer also changes these files a little, so git lists them as changed. Those changes mean nothing. Close the app and undo them with:

```powershell
git restore chroma_db
```
