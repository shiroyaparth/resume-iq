
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to ResumeIQ - AI Resume Analyzer"
    }


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "message": "ResumeIQ API is running"
    }


def test_health_response_schema():
    response = client.get("/health")
    data = response.json()

    assert isinstance(data["status"], str)
    assert isinstance(data["message"], str)


def test_upload_resume_success():
    response = client.post(
        "/upload-resume",
        files={
            "resume": (
                "resume.pdf",
                b"%PDF-1.4 test content",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 200
    assert response.json() == {
        "filename": "resume.pdf",
        "message": "Resume uploaded successfully"
    }


def test_upload_resume_invalid_file():
    response = client.post(
        "/upload-resume",
        files={
            "resume": (
                "resume.txt",
                b"test content",
                "text/plain"
            )
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Only PDF files are allowed"


def test_upload_resume_missing_file():
    response = client.post("/upload-resume")

    assert response.status_code == 422