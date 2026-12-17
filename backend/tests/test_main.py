from fastapi.testclient import TestClient
from app import main
from pathlib import Path
from app.services.ai.provider import AIProvider, AIProviderError
from app.services.ai.schemas import AIAnalysis
from tests.test_ai_provider import VALID


client = TestClient(main.app)
import pytest
from app import database


@pytest.fixture(autouse=True)
def temp_database(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.init_db()

class FakeProvider(AIProvider):
    def __init__(self, fail=False):
        self.fail = fail

    def analyze(self, resume_text, job_description):
        if self.fail:
            raise AIProviderError("down")
        return AIAnalysis.model_validate(VALID)


@pytest.fixture(autouse=True)
def fake_ai():
    main.app.dependency_overrides[main.get_provider] = lambda: FakeProvider()
    yield
    main.app.dependency_overrides.clear()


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

def test_upload_resume_saves_file(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "UPLOAD_DIR", tmp_path)

    file_content = b"%PDF-1.4 test content"

    response = client.post(
        "/upload-resume",
        files={
            "resume": (
                "resume.pdf",
                file_content,
                "application/pdf"
            )
        }
    )

    assert response.status_code == 200

    saved_files = list(tmp_path.glob("*.pdf"))

    assert len(saved_files) == 1
    assert saved_files[0].read_bytes() == file_content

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


def test_upload_resume_invalid_pdf_content(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "UPLOAD_DIR", tmp_path)

    response = client.post(
        "/upload-resume",
        files={
            "resume": (
                "fake.pdf",
                b"This is not a real PDF file",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid PDF file"
    assert len(list(tmp_path.glob("*.pdf"))) == 0

def test_upload_resume_exceeds_size_limit(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "UPLOAD_DIR", tmp_path)
    monkeypatch.setattr(main, "MAX_UPLOAD_SIZE", 10)

    file_content = b"%PDF-" + b"A" * 10

    response = client.post(
        "/upload-resume",
        files={
            "resume": (
                "large.pdf",
                file_content,
                "application/pdf"
            )
        }
    )

    assert response.status_code == 413
    assert response.json()["detail"] == "File size exceeds 5 MB limit"
    assert len(list(tmp_path.glob("*.pdf"))) == 0

def test_cors_allows_local_frontend():
    response = client.options(
        "/upload-resume",
        headers={
            "Origin": "http://127.0.0.1:5500",
            "Access-Control-Request-Method": "POST"
        }
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == (
        "http://127.0.0.1:5500"
    )

def test_cors_blocks_unauthorized_origin():
    response = client.options(
        "/upload-resume",
        headers={
            "Origin": "http://malicious-site.com",
            "Access-Control-Request-Method": "POST"
        }
    )

    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers

FIXTURE = Path(__file__).parent / "fixtures" / "resume.pdf"


def test_analyze_success():
    with open(FIXTURE, "rb") as f:
        response = client.post(
            "/analyze",
            files={"resume": ("resume.pdf", f, "application/pdf")},
            data={"job_description": "Python developer"},
        )

    assert response.status_code == 200
    data = response.json()
    assert data["analysis_version"] == 2
    assert data["match_score"] == 70
    assert data["label"] == "Good Match"
    assert len(data["category_scores"]) == 6
    assert data["keywords"]["matched"] == ["Python"]


def test_analyze_empty_job_description():
    with open(FIXTURE, "rb") as f:
        response = client.post(
            "/analyze",
            files={"resume": ("resume.pdf", f, "application/pdf")},
            data={"job_description": "   "},
        )

    assert response.status_code == 400
    assert response.json()["detail"] == "Job description is required"


def test_analyze_fake_pdf():
    response = client.post(
        "/analyze",
        files={"resume": ("fake.pdf", b"not a pdf", "application/pdf")},
        data={"job_description": "Python"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid PDF file"

def test_history_empty():
    response = client.get("/history")

    assert response.status_code == 200
    assert response.json() == []


def test_history_after_analyze():
    with open(FIXTURE, "rb") as f:
        client.post(
            "/analyze",
            files={"resume": ("resume.pdf", f, "application/pdf")},
            data={"job_description": "JavaScript, Docker, AWS"},
        )

    response = client.get("/history")
    rows = response.json()

    assert response.status_code == 200
    assert len(rows) == 1
    assert rows[0]["filename"] == "resume.pdf"
    assert rows[0]["match_score"] == 70
    assert rows[0]["status"] == "completed"


def test_get_analysis_by_id():
    with open(FIXTURE, "rb") as f:
        analyze_response = client.post(
            "/analyze",
            files={"resume": ("resume.pdf", f, "application/pdf")},
            data={"job_description": "JavaScript, Docker, AWS"},
        )

    analysis_id = analyze_response.json()["id"]
    response = client.get(f"/analysis/{analysis_id}")

    assert response.status_code == 200
    assert response.json()["id"] == analysis_id
    assert response.json()["match_score"] == 70


def test_get_analysis_not_found():
    response = client.get("/analysis/does-not-exist")

    assert response.status_code == 404
    assert response.json()["detail"] == "Analysis not found"

def test_analyze_ai_failure_returns_503():
    main.app.dependency_overrides[main.get_provider] = lambda: FakeProvider(fail=True)

    with open(FIXTURE, "rb") as f:
        response = client.post(
            "/analyze",
            files={"resume": ("resume.pdf", f, "application/pdf")},
            data={"job_description": "Python developer"},
        )

    assert response.status_code == 503
    assert "temporarily unavailable" in response.json()["detail"]
    assert client.get("/history").json() == []