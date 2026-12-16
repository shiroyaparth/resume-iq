from pathlib import Path
from app.services.pdf_parser import extract_text

FIXTURE = Path(__file__).parent / "fixtures" / "resume.pdf"


def test_extract_text_returns_content():
    text = extract_text(FIXTURE.read_bytes())
    assert "Jane Doe" in text
    assert "TECHNICAL SKILLS" in text