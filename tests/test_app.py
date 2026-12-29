import pytest
from streamlit.testing.v1 import AppTest

from fake_client import FakeClient
from harness import runner


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setattr(runner, "LOGS_DIR", tmp_path / "logs")
    monkeypatch.setattr(runner, "load_settings", lambda: ("fake-key", "claude-sonnet-5"))
    monkeypatch.setattr(runner, "make_client", lambda key: FakeClient())
    original = runner.run_one
    monkeypatch.setattr(runner, "run_one", lambda **kw: original(
        **kw, runs_dir=tmp_path / "runs", logs_dir=tmp_path / "logs"))
    return AppTest.from_file(str(runner.ROOT / "app.py"), default_timeout=40).run()


def test_run_edit_prompt_replay_and_compare(app):
    assert not app.exception
    app.text_area[1].set_value("Edited system prompt")
    app.button[0].click().run()
    assert not app.exception
    text = " ".join(m.value for m in app.markdown)
    assert "Lượt 5" in text and "`invoice.py` dòng" in text
    assert any("Test cuối: PASS" in s.value for s in app.success)
    app.selectbox[1].set_value("B")
    app.button[0].click().run()
    assert not app.exception
    logs = [runner.read_json(p) for p in runner.LOGS_DIR.glob("*.json")]
    assert sorted(r["experiment"] for r in logs) == ["B", "baseline"]
    assert all(r["system"] == "Edited system prompt" for r in logs)
    assert any("Token đọc từ cache" in m.value for m in app.markdown)


def test_missing_key_blocks_run(app, monkeypatch):
    monkeypatch.setattr(runner, "load_settings", lambda: (None, None))
    app.run()
    assert app.button[0].disabled and app.warning
