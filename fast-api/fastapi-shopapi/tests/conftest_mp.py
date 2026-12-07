# tests/conftest_mp.py
import pytest
from fastapi.testclient import TestClient

from app.presentation.main_mp import app_mp


@pytest.fixture()
def client_mp() -> TestClient:
    return TestClient(app_mp)
