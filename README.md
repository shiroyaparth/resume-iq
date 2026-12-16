# ResumeIQ - AI Resume Analyzer

Upload a resume (PDF) and a job description, and get a match score,
matched and missing keywords, strengths, improvements and recommendations.

## Tech stack
- Backend: Python, FastAPI, SQLite, pypdf
- Frontend: HTML, Tailwind CSS, JavaScript

## Run the backend
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
API docs: http://127.0.0.1:8000/docs

## Run the frontend
Open the frontend folder in VS Code and start `index.html` with
Live Server on port 5500 (the backend CORS allows only this port).

## API endpoints
| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Health check |
| POST | /upload-resume | Upload and save a PDF |
| POST | /analyze | Analyze resume (form-data: resume, job_description) |
| GET | /history | List past analyses |
| GET | /analysis/{id} | Get one full analysis |

## Run tests
```bash
cd backend
python -m pytest
```

## Team
- Backend: Parth Shiroya
- Frontend: manav chauhan