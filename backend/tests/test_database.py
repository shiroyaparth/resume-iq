from app import database


def test_save_and_get_analysis(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.init_db()

    result = {"match_score": 80, "label": "Good Match"}
    database.save_analysis("abc123", "resume.pdf", 80, result)

    assert database.get_analysis("abc123") == result


def test_get_analysis_not_found(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.init_db()

    assert database.get_analysis("does-not-exist") is None


def test_list_analyses(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.init_db()

    database.save_analysis("id1", "first.pdf", 60, {"a": 1})
    database.save_analysis("id2", "second.pdf", 90, {"b": 2})

    rows = database.list_analyses()

    assert len(rows) == 2
    assert rows[0]["id"] == "id2"
    assert rows[1]["id"] == "id1"
    assert rows[0]["filename"] == "second.pdf"
    assert rows[0]["status"] == "completed"
    assert "result_json" not in rows[0]