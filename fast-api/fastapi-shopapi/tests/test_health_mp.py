# tests/test_health_mp.py
# pytest solo auto-carga fixtures desde conftest.py, por eso lo importamos
from tests.conftest_mp import client_mp  # noqa: F401


def test_health_check_mp(client_mp):
    response = client_mp.get("/api/health/")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "1.0-motos"}


def test_debug_users_sample_mp(client_mp):
    response = client_mp.get("/api/_debug/users-sample/")
    assert response.status_code == 200
    body = response.json()
    assert body["usuario"] == "asesor_demo"
    assert "hashed_password" not in body
