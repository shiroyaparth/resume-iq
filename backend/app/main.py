
from fastapi import FastAPI

app = FastAPI(title="ResumeIQ API")


@app.get("/")
def root():
    return {"message": "Welcome to ResumeIQ API"}


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "ResumeIQ API is running"
    }