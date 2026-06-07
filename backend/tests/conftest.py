import os

os.environ["DATABASE_URL"] = "sqlite:///./test_governance.db"

import pytest
from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.seed import seed


@pytest.fixture(autouse=True)
def seeded_database():
    with SessionLocal() as db:
        seed(db)
    yield


@pytest.fixture
def client():
    return TestClient(app)

