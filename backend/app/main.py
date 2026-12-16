
from fastapi import FastAPI , UploadFile , File , HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from uuid import uuid4

app = FastAPI(title="ResumeIQ API")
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
