from fastapi.testclient import TestClient

from app.main import app
from app.db.database import get_db 

client = TestClient(app)

class FakeWorkingDB:
    def execute(self, query):
        return None


class FakeBrokenDB:
    def execute(self, query):
        raise Exception("database unreachable")


def test_health_ok_when_database_works():
    app.dependency_overrides[get_db] = lambda: FakeWorkingDB()
    response = client.get("/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}
    app.dependency_overrides.clear()


def test_health_503_when_database_is_down():
    app.dependency_overrides[get_db] = lambda: FakeBrokenDB()
    response = client.get("/v1/health")
    assert response.status_code == 503
    assert response.json()["database"] == "unreachable"
    app.dependency_overrides.clear()