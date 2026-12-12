
from fastapi import FastAPI , UploadFile , File , HTTPException
from pydantic import BaseModel

app = FastAPI(title="ResumeIQ API")

class HealthResponse(BaseModel):
    status: str
    message: str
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
    if not resume.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )
    return {
        "filename": resume.filename,
        "message": "Resume uploaded successfully"
    }
