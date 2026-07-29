# Voice2Vision

**AI Meeting Intelligence & Action Planning Agent.**

Voice2Vision turns an **already-transcribed** meeting transcript into a structured, human-approved
execution plan — decisions, action items, owners, deadlines, dependencies, conflicts, and missing
information — every one of them traceable back to the exact line of the transcript that supports it.

Voice2Vision does **not** transcribe audio/video. It starts from text you paste or upload.

```
Transcript → understand_meeting() → create_action_plan() → Human Approval
                                                                  ↓
                                                     write_follow_up_email() → Human Approval → Gmail
```

---

## 1. Architecture

```
voice2vision/
├── backend/          FastAPI + SQLAlchemy + PostgreSQL
│   └── app/
│       ├── ai/           centralized AI service, prompts, structured-output schemas
│       ├── skills/        understand_meeting, create_action_plan, write_follow_up_email
│       ├── agents/        workflow.py orchestrates the skills end-to-end
│       ├── api/           FastAPI routers (meetings, actions, email, integrations)
│       ├── models/        SQLAlchemy ORM models
│       ├── schemas/       Pydantic API request/response schemas
│       ├── services/      transcript parsing, DB persistence + evidence linking
│       └── integrations/  real Gmail send via SMTP (App Password)
├── frontend/         React + Vite + TypeScript + Tailwind
│   └── src/
│       ├── pages/         Dashboard, NewMeeting, MeetingPage, Integrations
│       ├── components/    ActionPlanTable, DecisionCard, ConflictCard, MissingInfoCard,
│       │                  TranscriptView, EmailEditor, EvidenceModal
│       └── services/api.ts   all HTTP calls to the backend
└── README.md
```

The AI model is never hard-coded outside of `backend/app/ai/service.py`. Swap providers/models
by changing `AI_API_KEY` / `AI_MODEL` in `.env` — nothing else in the app needs to change.

---

## 2. Requirements

- Python 3.11+
- Node.js 18+
- PostgreSQL 16+ installed and running locally
- An Anthropic API key (or another provider — see "AI API setup" below)

---

## 3. Installation (Windows / PowerShell)

### 3.1 Set up PostgreSQL

Install [PostgreSQL](https://www.postgresql.org/download/windows/) locally (or use an existing
instance), then create the database:

```powershell
createdb -U postgres voice2vision
```

Make sure the user/password/port match `DATABASE_URL` in `backend/.env` (see below) — the
default assumes user `postgres`, password `postgres`, host `localhost`, port `5432`.

### 3.2 Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
# now edit .env and fill in AI_API_KEY at minimum
uvicorn app.main:app --reload
```

The backend runs at `http://localhost:8000`. Interactive API docs: `http://localhost:8000/docs`.
On first startup it creates all tables automatically (no separate migration step needed for the MVP).

### 3.3 Frontend

```powershell
cd frontend
npm install
copy .env.example .env
npm run dev
```

The frontend runs at `http://localhost:5173`.

---

## 4. Environment variables

### backend/.env

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | Postgres connection string for your local instance. |
| `AI_API_KEY` | **Required.** Your iHQ LiteLLM proxy key (see `litellm-api-keys.xlsx`). |
| `AI_MODEL` | Model string, default `anthropic/claude-haiku-4-5`. |
| `AI_BASE_URL` | OpenAI-compatible endpoint, default `https://litellm.i-hq.tech/v1`. Leave blank to call OpenAI directly instead. |
| `GMAIL_ADDRESS` / `GMAIL_APP_PASSWORD` | Gmail SMTP credentials (only needed with `DEMO_MODE=false`). |
| `SECRET_KEY` | Any random string. |
| `FRONTEND_URL` / `BACKEND_URL` | Used for CORS. |
| `DEMO_MODE` | `true` (default): Gmail sending is simulated and clearly labeled. `false`: real Gmail is used. |

### frontend/.env

| Variable | Purpose |
|---|---|
| `VITE_API_URL` | Base URL of the backend, default `http://localhost:8000`. |

---

## 5. AI API setup

Voice2Vision talks to the AI model through the official `openai` Python SDK, pointed at the
**iHQ LiteLLM proxy** (`https://litellm.i-hq.tech`, OpenAI-compatible) instead of OpenAI directly.
Everything is called from a single centralized module: `backend/app/ai/service.py`.

1. Get a team key from `litellm-api-keys.xlsx` (each key has a $3 lifetime budget).
2. Put it in `backend/.env` as `AI_API_KEY=sk-...`.
3. `AI_MODEL` defaults to `anthropic/claude-haiku-4-5` — see the full list via `GET /v1/models`
   on the proxy. `AI_BASE_URL` points at the proxy; leave it blank to call OpenAI directly with
   a regular OpenAI key instead.
4. Check remaining budget any time with:
   ```
   curl "https://litellm.i-hq.tech/key/info" -H "Authorization: Bearer sk-<your-key>"
   ```

If you want to use a different provider (Anthropic's own SDK, etc.), the only file you need to
change is `backend/app/ai/service.py` — every skill (`understand_meeting`, `create_action_plan`,
`write_follow_up_email`) calls the single `call_structured()` function in that file and never
talks to a provider SDK directly.

---

## 6. Gmail setup (SMTP + App Password)

Voice2Vision sends real email through Gmail's SMTP server using an App Password — no Google
Cloud project or OAuth consent screen required.

1. Enable **2-Step Verification** on the Gmail account, if not already on: https://myaccount.google.com/security.
2. Generate an App Password at https://myaccount.google.com/apppasswords (choose "Mail" / "Other").
3. Put the Gmail address and the 16-character app password into `backend/.env` as
   `GMAIL_ADDRESS` / `GMAIL_APP_PASSWORD`.
4. Set `DEMO_MODE=false` once you're ready to send real emails, then restart the backend.
5. Check status any time on the **Integrations** page in the app.

---

## 7. Demo mode

With `DEMO_MODE=true` (the default), you can run the entire workflow — including "sending" the
follow-up email — without any Gmail credentials. Every simulated action is clearly labeled
(email status shows "(simulated)") so it's never confused with a real external operation.

---

## 8. How to run

```powershell
# Make sure your local PostgreSQL service is running, then:

# Terminal 1
cd backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload

# Terminal 2
cd frontend
npm run dev
```

Open `http://localhost:5173`.

---

## 9. How to test the complete workflow

1. Open the app → **Analyze New Meeting**.
2. Click **Use sample transcript** (or paste your own), then **Analyze Meeting**.
3. Wait for processing → you land on the meeting page.
4. **Action Plan** tab: review AI-suggested owners/deadlines/priorities. Approve, edit, or reject each item.
5. **Follow-up Email** tab: click **Generate Draft** (requires at least one approved action item).
6. Edit the To/Subject/Body as needed, click **Approve**, then **Send**.
7. Confirm the status becomes "Sent" (and, in demo mode, is labeled "(simulated)").

### Backend tests

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
pytest
```

The test suite mocks the AI calls (no API key required to run tests) and specifically verifies:
- Empty transcript is rejected
- Transcript → analysis → action items pipeline persists correctly
- Evidence linking works
- Approve / Reject / Edit action item flows
- **Unapproved email → Gmail send fails (403)**
- Email approval requires a recipient
- AI structured-output validation retries once, then raises a clear error on repeated invalid JSON

---

## 10. Known limitations

### IMPLEMENTED AND TESTED
- Full backend architecture (models, schemas, skills, agent workflow, API routes)
- Backend test scenarios listed above, run against a real FastAPI app with a
  mocked AI layer and an isolated SQLite test database
- Server-side enforcement (not just UI buttons) that unapproved emails can't be sent
- Demo-mode simulation for Gmail sending, clearly labeled as simulated

### REQUIRES YOUR CREDENTIALS / CONFIGURATION
- Real AI provider calls (a real `AI_API_KEY` is required; the code path is implemented and
  unit-tested with a mocked client)
- Real Gmail OAuth flow and email sending (requires your Google Cloud OAuth credentials)

### Design notes / MVP simplifications
- Database migrations use `Base.metadata.create_all()` on startup rather than Alembic — fine for
  an MVP, but you'll want real migrations before this goes further than local dev.
- The evidence-linking heuristic (`_find_segment_id`) matches AI-provided quotes back to transcript
  segments via substring/speaker matching. It's a reasonable MVP approach but not bulletproof for
  heavily paraphrased AI quotes.
