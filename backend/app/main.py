
from fastapi import FastAPI , UploadFile , File , HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from uuid import uuid4
from fastapi import Form
from app.services.pdf_parser import extract_text
import logging

from fastapi import Depends
from fastapi.concurrency import run_in_threadpool

from app.services.ai.engine import run_analysis
from app.services.ai.gemini_provider import GeminiProvider
from app.services.ai.provider import AIProvider, AIProviderError
from app import database

logger = logging.getLogger(__name__)


def get_provider() -> AIProvider:
    return GeminiProvider()

app = FastAPI(title="ResumeIQ API")
database.init_db()
UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
MAX_UPLOAD_SIZE = 5 * 1024 * 1024

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

class HealthResponse(BaseModel):
    status: str
    message: str

async def read_valid_pdf(resume: UploadFile) -> bytes:
    if not (resume.filename or "").lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    content = await resume.read(MAX_UPLOAD_SIZE + 1)

    if len(content) > MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds 5 MB limit"
        )

    if not content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file"
        )

    return content

@app.get("/")
def root():
    return {"message": "Welcome to ResumeIQ - AI Resume Analyzer"}


@app.get("/health", response_model=HealthResponse)
def health_check():
    return {
        "status": "healthy",
        "message": "ResumeIQ API is running"
    }

@app.post("/upload-resume")
async def upload_resume(resume: UploadFile = File(...)):
    file_content = await read_valid_pdf(resume)

    saved_filename = f"{uuid4().hex}.pdf"
    file_path = UPLOAD_DIR / saved_filename
    file_path.write_bytes(file_content)

    return {
        "filename": resume.filename,
        "message": "Resume uploaded successfully"
    }

@app.post("/analyze")
async def analyze_resume(
    resume: UploadFile = File(...),
    job_description: str = Form(...),
    provider: AIProvider = Depends(get_provider),
):
    content = await read_valid_pdf(resume)

    if not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description is required"
        )

    try:
        text = extract_text(content)
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Could not read PDF"
        )

    if not text:
        raise HTTPException(
            status_code=422,
            detail="No text found in PDF (scanned resume?)"
        )

    try:
        result = await run_in_threadpool(
            run_analysis, provider, text, job_description
        )
    except AIProviderError:
        logger.error("AI analysis failed for %s", resume.filename)
        raise HTTPException(
            status_code=503,
            detail="Intelligent analysis is temporarily unavailable. Please try again later."
        )

    analysis_id = uuid4().hex
    response_data = {
        "id": analysis_id,
        "filename": resume.filename,
        "message": "Resume analyzed successfully",
        **result,
    }

    database.save_analysis(
        analysis_id,
        resume.filename,
        result["match_score"],
        response_data,
    )

    return response_data

@app.get("/history")
def get_history():
    return database.list_analyses()


@app.get("/analysis/{analysis_id}")
def get_analysis_by_id(analysis_id: str):
    result = database.get_analysis(analysis_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Analysis not found"
        )

    return result