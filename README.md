# 🔬 AI Research Agent

Type a topic and one CrewAI agent searches the web (DuckDuckGo, free), then writes a
sourced report with Google Gemini.

## File structure

```
ai-research-agent/
├── app.py                      # the web page (Streamlit)
├── agent.py                    # the CrewAI agent + model fallback
├── search_tool.py              # DuckDuckGo search tool
├── config.py                   # models and limits (edit here)
├── styles.py                   # colours and header
├── export.py                   # download files
├── quiz.py                     # quiz mode for chemistry teachers
├── requirements.txt            # libraries
├── README.md
├── .gitignore                  # keeps your key off GitHub
└── .streamlit/
    ├── config.toml             # theme
    └── secrets.toml.example    # shows where the key goes
```

**Quiz tab:** creates chemistry quizzes for classes 9 to 12, with a student paper and an
answer key. It uses no web search and does not know the FBISE syllabus, so paste the learning
outcomes and check every answer.

## Step 1: Get a free Gemini key
1. Open https://aistudio.google.com/apikey and sign in with Google.
2. Click **Create API key** and copy it.
3. Never paste this key into your code or upload it to GitHub.

## Step 2: Run on your computer (recommended)
1. Install **Python 3.12** from https://www.python.org/downloads/
   (on Windows, tick **Add python.exe to PATH**). Python 3.14 will NOT work with CrewAI.
2. Unzip the project and open a terminal inside the `ai-research-agent` folder.
3. Create a private environment and install the libraries.

Windows:
```
py -3.12 -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```
Mac / Linux:
```
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```
If Windows blocks `activate`, use Command Prompt instead of PowerShell.

4. In `.streamlit`, copy `secrets.toml.example`, name the copy `secrets.toml`
   and paste your key inside the quotes.
5. Start the app:
```
streamlit run app.py
```

## Step 3: Upload to GitHub
1. Create an account at https://github.com
2. Click **+** (top right) > **New repository**. Name it `ai-research-agent`, then **Create repository**.
3. Click **uploading an existing file**.
4. Drag in the CONTENTS of the folder (not the folder itself). `app.py` must be at the top level.
   Do NOT upload `venv` or `secrets.toml`.
5. Click **Commit changes**.
6. Check that `.streamlit/config.toml` and `.gitignore` are there. Names starting with a dot
   are hidden on Mac (press Cmd+Shift+. to show them). If missing, use
   **Add file > Create new file**, type `.streamlit/config.toml` as the name and paste the content.

## Step 4: Deploy on Streamlit Community Cloud
1. Go to https://share.streamlit.io and sign in with GitHub.
2. Click **Create app**, then choose that you already have an app.
3. Pick your repository, branch `main`, main file path `app.py`.
4. Click **Advanced settings**:
   - **Python version: 3.12**
   - **Secrets:** `GEMINI_API_KEY = "your-real-key"`
5. Click **Save**, then **Deploy**. The first build takes a few minutes.

## Many users and free limits
- Free limits belong to your Google **project**, not to each visitor. Extra keys in the same
  project do not add quota. See your real limits in Google AI Studio.
- One report uses several requests (roughly one per search, plus one to write).
- The app already helps: backup models, saved reports for 6 hours, a 30 second wait per
  visitor, at most 2 reports at once, and visitors can use their own key.
- For heavy public use, turn on billing in Google AI Studio and set a spending limit.

## Common problems
| Problem | Fix |
|---|---|
| Error while installing | Use Python 3.12 |
| "Google rejected the API key" | Copy the key again, keep the quotes in secrets |
| "All Gemini models are busy" | Free quota used up: wait, or try tomorrow |
| "Web search returned nothing" | DuckDuckGo sometimes blocks cloud servers: wait and retry |
| App error on Streamlit Cloud | Click **Manage app** (bottom right) and read the log |

## Privacy
On the free tier Google may use prompts to improve its products. Do not enter private data.
Finished reports are shared: another visitor asking the exact same topic sees the saved report.
