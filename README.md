# MeetBrief – AI Meeting Summarizer & Action Tracker 🧠📋

MeetBrief is a FastAPI-based web app that turns messy meeting notes or transcripts into:

- A **concise summary**
- Structured **action items** (owner, task, due date, priority)
- **Open questions** and **risks/blockers**

Paste your raw notes from Zoom/Teams/Google Meet/Notion/Docs, click analyze, and get a clean, structured snapshot you can drop into Jira, Notion, or your project doc.

---

## ✨ Features

- 📝 **Paste raw notes / transcript** – no strict format required  
- 📌 **Summary bullets** – 3–6 clear points capturing what actually happened  
- ✅ **Action items** with:
  - `owner`
  - `task`
  - `due` (if mentioned)
  - `priority` (`high` / `medium` / `low`)  
- ❓ **Open questions** – unresolved decisions, missing info  
- ⚠️ **Risks / blockers** – things that might derail progress  
- 🌐 Simple **HTML UI** (no JS frameworks)  
- 🧩 JSON API endpoint for programmatic use (`/api/analyze`)

Backed by OpenAI’s chat completions API for natural language understanding.

---

## 🧱 Tech Stack

- **Backend:** FastAPI
- **Templating:** Jinja2
- **Server:** Uvicorn (for local dev)
- **Language:** Python 3.10+
- **LLM:** OpenAI `chat.completions` (e.g. `gpt-4.1-mini`)
- **Config:** `.env` via `python-dotenv`

---

## 📁 Project Structure

```text
meetbrief/
├── main.py            # FastAPI app (routes + HTML + JSON API)
├── processor.py       # Core LLM logic: analyze_meeting()
├── requirements.txt   # Python dependencies
├── templates/
│   └── index.html     # UI for paste-and-analyze workflow
├── .env               # environment variables 
└── README.md          # Project documentation
```

- `main.py`  
  - Serves the HTML form at `/`
  - Handles POST form submission and renders results
  - Exposes `/api/analyze` for JSON-based calls

- `processor.py`  
  - Talks to OpenAI with a structured prompt
  - Returns cleaned Python dict:
    - `summary: list[str]`
    - `action_items: list[{owner, task, due, priority}]`
    - `open_questions: list[str]`
    - `risks: list[str]`

---

## ⚙️ Setup & Installation

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/meetbrief.git
cd meetbrief
```

Replace `<your-username>` with your GitHub username.

---

### 2. Create and activate a virtual environment

**Windows (PowerShell):**

```bash
python -m venv .venv
.\.venv\Scripts\Activate
```

**macOS / Linux:**

```bash
python -m venv .venv
source .venv/bin/activate
```

---

### 3. Install dependencies

`requirements.txt`:

```text
fastapi
uvicorn
jinja2
python-dotenv
openai
```

Install:

```bash
pip install -r requirements.txt
```

---

## 🔐 Environment Variables

Use the provided `.env.example`:

```bash
cp .env.example .env
```

Edit `.env` and set your OpenAI key:

```text
OPENAI_API_KEY=sk-xxxxxx_your_real_openai_key_here
```

> `OPENAI_API_KEY` **must not** be committed to Git – `.env` should be in `.gitignore`.

---

## ▶️ Running the App (Local)

Start the FastAPI app with Uvicorn:

```bash
uvicorn main:app --reload
```

You should see logs similar to:

```text
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

Open your browser at:

```text
http://127.0.0.1:8000/
```

---

## 💬 How to Use (Web UI)

1. Go to the home page (`/`).
2. Paste your meeting notes / transcript into the **“Paste meeting notes”** textarea.  
   Examples:
   - Bullet-style notes from a standup  
   - Rough transcript from Zoom/Teams  
   - Mixed bullets and paragraphs from Notion/Docs
3. Click **“🧠 Analyze meeting”**.
4. The right-hand panel shows:

   - **Summary** (bullet list, 3–6 bullets)
   - **Action items** with:
     - Owner
     - Task
     - Due date (if any)
     - Priority (high/medium/low)
   - **Open questions**
   - **Risks / blockers**

Copy any section directly into your project tracker.

---

## 🧩 JSON API Usage

There’s also a simple JSON endpoint.

**Endpoint:**

```http
POST /api/analyze
Content-Type: application/json
```

**Body:**

```json
{
  "notes": "raw meeting transcript or notes here..."
}
```

**Response (example):**

```json
{
  "summary": [
    "Team discussed ETL pipeline failures due to schema changes.",
    "Sahil will update schema mapping and add more logging.",
    "Decision on backfilling last 7 days is pending PM input."
  ],
  "action_items": [
    {
      "owner": "Sahil",
      "task": "Update schema mapping in ETL job and improve error logging.",
      "due": "this week",
      "priority": "high"
    },
    {
      "owner": "Unassigned",
      "task": "Decide whether to backfill last 7 days of data.",
      "due": "",
      "priority": "medium"
    }
  ],
  "open_questions": [
    "Will the team backfill the last 7 days of data?",
    "Do we need additional monitoring alerts for ETL failures?"
  ],
  "risks": [
    "Ongoing ETL failures may delay reporting if schema changes continue untracked."
  ]
}
```

> For now, the endpoint is kept very simple; in production you’d usually add auth/rate-limiting.

---

## 🧠 How It Works (High Level)

1. **User input**  
   Raw text is posted from form or API.

2. **LLM processing (`processor.py`)**
   - Builds a prompt instructing the model to:
     - Summarize the meeting.
     - Extract structured action items.
     - Identify open questions and risks.
   - Requests **strict JSON** output from the model.
   - Parses JSON and normalizes fields (owner, priority, etc.).

3. **Rendering**  
   - For HTML UI: Jinja template displays lists and badges.
   - For JSON API: FastAPI simply returns the dict as JSON.

No database, no state beyond a single request → result.

---

## ⚠️ Limitations

- **No persistence**  
  Data is not stored anywhere; every analysis is stateless.
- **Owner & due dates are weakly inferred**  
  If the notes don’t clearly mention who/when, the model uses `"Unassigned"` and empty due date.
- **Not a source of truth**  
  It’s a drafting assistant. Human review is still required before assigning tasks or escalating risks.
- **Dependent on prompt + model**  
  Quality of extraction depends on:
  - How clean/structured your notes are
  - The underlying LLM behavior

---

## 🚀 Deployment Ideas

For a real deployment:

- **Backend only**:
  - Dockerize and deploy to Render, Railway, Fly.io, etc.
- **Reverse proxy**:
  - Put Nginx in front of Uvicorn/Gunicorn.
- **Security**:
  - Add simple auth (basic auth, API keys, or OAuth) for the `/api/analyze` endpoint.
- **Logging & monitoring**:
  - Log requests/responses (sanitized) to track usage and failures.

---

## 🔮 Future Improvements

- Upload **.txt / .md / .docx / .srt** files instead of just text.
- Multi-meeting history with persistent storage (SQLite/Postgres).
- Export:
  - As Markdown
  - As Jira tickets or GitHub issues via API.
- Label meetings (e.g., `standup`, `retro`, `client call`) and tweak prompt style based on type.
- Add time estimates to action items when explicitly discussed.

---

## 📄 License

```text
MIT License

Copyright (c) 2025 Sahilsingh Khalsa

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights  
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell  
copies of the Software, and to permit persons to whom the Software is  
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in  
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR  
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,  
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE  
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER  
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,  
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN  
THE SOFTWARE.
```