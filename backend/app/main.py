
from fastapi import FastAPI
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