"""Pruebas de regresión de seguridad para vzeta-docker-deploy."""

from pathlib import Path
import sys
import pytest

REPO_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_DIR / "app"))

import app as vzeta_app  # noqa: E402


def test_security_headers_present_on_flask_response():
    @vzeta_app.app.route("/healthz-test")
    def _hz():
        return "ok"

    client = vzeta_app.app.test_client()
    resp = client.get("/healthz-test")
    assert resp.status_code == 200
    assert resp.headers.get("X-Content-Type-Options") == "nosniff"
    assert resp.headers.get("X-Frame-Options") == "SAMEORIGIN"
    assert resp.headers.get("Referrer-Policy") == "no-referrer"


def test_no_hardcoded_db_password_fallback(monkeypatch):
    monkeypatch.delenv("DB_PASSWORD", raising=False)
    with pytest.raises(RuntimeError, match="DB_PASSWORD"):
        vzeta_app.get_db_connection()


def test_docker_and_compose_hardened():
    compose = (REPO_DIR / "docker-compose.yml").read_text(encoding="utf-8")
    dockerfile = (REPO_DIR / "Dockerfile").read_text(encoding="utf-8")
    assert "PASSWORD: secret" not in compose
    assert "no-new-privileges:true" in compose
    assert "USER appuser" in dockerfile
    assert (REPO_DIR / ".env.example").exists()
