# ResumeIQ: AI Resume Analyzer

ResumeIQ compares a resume (PDF) with a job description and produces an
evidence-based match report, instead of simple keyword counting.

An AI model reads the resume and extracts **evidence** for each job requirement.
Our own backend code then calculates the final score with fixed weights, so the
same evidence always gives the same score.

## Features

- Upload a PDF resume and paste a job description
- Context-aware analysis: understands related skills and project work, not only exact words
- Evidence levels: a skill used in a job or project counts more than one only listed in a skills section (resists keyword stuffing)
- Transparent score made of 6 weighted categories
- Overall assessment, strengths, missing skills and improvement suggestions
- Project recommendations and resume writing tips (vague bullets, missing results)
- Analysis history saved in a local SQLite database
- Clear error when the AI is unavailable (no hidden keyword fallback)

## Tech stack

| Part | Technology |
|---|---|
| Backend | Python, FastAPI, Pydantic, SQLite, pypdf |
| AI | Google Gemini API (free tier), behind a swappable provider interface |
| Frontend | HTML, Tailwind CSS, JavaScript |
| Tests and CI | pytest, GitHub Actions |

## How it works

```
PDF + job description
        |
        v
POST /analyze -> validate PDF -> extract text (pypdf)
        |
        v
AI provider (Gemini): structured evidence for each requirement
        |
        v
Pydantic validation (invalid AI output is rejected)
        |
        v
Scoring engine: weighted score calculated by our own code
        |
        v
Save to SQLite -> JSON response -> Results page
```

### Scoring

| Category | Weight |
|---|---|
| Technical Skills | 30% |
| Relevant Experience | 20% |
| Project Relevance | 20% |
| Responsibilities Match | 10% |
| Education and Qualifications | 10% |
| Overall Role Alignment | 10% |

Each job requirement has an importance (required, preferred, nice to have),
a status (strong, partial, related, missing) and an evidence level
(experience, project, skills list, none). Missing evidence earns no credit.

## Project structure

```
resume-iq/
├── .github/                      # CI workflow, PR template, CODEOWNERS
├── backend/
│   ├── app/
│   │   ├── main.py               # API routes
│   │   ├── database.py           # SQLite storage
│   │   └── services/
│   │       ├── pdf_parser.py     # PDF text extraction
│   │       ├── analyzer.py       # old keyword analyzer (not used by /analyze)
│   │       └── ai/
│   │           ├── schemas.py             # Pydantic models for AI output
│   │           ├── prompts.py             # prompts with injection protection
│   │           ├── provider.py            # AIProvider interface
│   │           ├── gemini_provider.py     # Gemini implementation (default)
│   │           ├── anthropic_provider.py  # optional second provider (unused by default)
│   │           ├── parsing.py             # validates AI JSON
│   │           ├── scoring.py             # weighted score calculation
│   │           └── engine.py              # combines AI evidence and scoring
│   ├── tests/
│   ├── .env.example
│   └── requirements.txt
├── frontend/                     # index.html, results.html, history.html, js/, css/
├── docs/
│   └── ai-analysis-contract.md   # API response format
└── README.md
```

## Getting started

### 1. Clone

```bash
git clone https://github.com/shiroyaparth/resume-iq.git
cd resume-iq
```

### 2. Get a free Gemini API key

1. Go to https://aistudio.google.com and sign in with a Google account.
2. Click **Get API key** and create a key.
3. Every developer uses **their own** key. Never share it and never commit it.

### 3. Set up the backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
```

Copy `backend/.env.example` to `backend/.env` and fill it in:

```
GEMINI_API_KEY=your-key-here
GEMINI_MODEL=gemini-3.5-flash
```

Model names change over time. If you get a 404, open the model list in Google
AI Studio and put a current **flash** model in `GEMINI_MODEL`.

Start the server (restart it after every `.env` change):

```bash
uvicorn app.main:app --reload
```

API docs: http://127.0.0.1:8000/docs

### 4. Run the frontend

Open the `frontend` folder in VS Code and start `index.html` with the
**Live Server** extension on **port 5500**. The backend CORS settings only
allow `127.0.0.1:5500` and `localhost:5500`.

## API

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Welcome message |
| GET | `/health` | Health check |
| POST | `/upload-resume` | Validate and save a PDF |
| POST | `/analyze` | Analyze a resume (form-data: `resume`, `job_description`) |
| GET | `/history` | List past analyses, newest first |
| GET | `/analysis/{id}` | Full saved result |

The full response format is in [`docs/ai-analysis-contract.md`](docs/ai-analysis-contract.md).

### Errors

| Status | Meaning |
|---|---|
| 400 | Not a PDF, invalid PDF, or empty job description |
| 413 | File larger than 5 MB |
| 422 | No readable text in the PDF (for example a scanned image) |
| 503 | AI unavailable or returned invalid output |

## Tests

```bash
cd backend
python -m pytest
```

Tests use a fake AI provider and fake HTTP clients, so they **never call the
real API** and need no key. The same tests run in GitHub Actions on every pull request.

## Troubleshooting

| Problem | Fix |
|---|---|
| `Gemini returned HTTP 404` | `GEMINI_MODEL` is wrong. Check the model list in AI Studio. |
| `Gemini returned HTTP 503` or `429` | Google is busy or the free limit was reached. Wait and retry. |
| `GEMINI_API_KEY is not set` | `.env` must be inside `backend/`. Restart the server after editing it. |
| "Could not connect to the server" | The backend is not running, or the frontend is not on port 5500. |

## Privacy

Resume text and job descriptions are sent to the Gemini API for analysis. On the
free tier, Google may use submitted data to improve its products. Use sample
resumes for testing and do not upload sensitive documents unless you accept
this. Uploaded PDFs and the SQLite database stay on your machine and are
excluded from git.

## Team and workflow

| Role | Name | Area |
|---|---|---|
| Backend (A) | Parth Shiroya | API, AI integration, scoring, database, tests |
| Frontend (B) | manav chauhan | UI, results and history pages |

- One branch per task, never push directly to `main`
- Small commits with clear messages (`feat:`, `fix:`, `test:`, `docs:`, `chore:`)
- Every change goes through a pull request reviewed by the other developer
- CI must be green before merging
- Never commit `.env`, `uploads/` or `*.db`

## Roadmap

- Ollama provider to run the analysis locally, so no data leaves the machine
- Delete and export history
- DOCX resume support
- Deployment