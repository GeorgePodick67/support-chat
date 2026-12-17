import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.deps import get_db
from app.core.database import Base
from app.main import app

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(autouse=True)
def prepare_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def get_auth_headers(username: str = "testuser", password: str = "pass1234") -> dict[str, str]:
    client.post("/auth/register", json={"username": username, "password": password})
    res = client.post("/auth/login", data={"username": username, "password": password})
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_create_session():
    headers = get_auth_headers()
    response = client.post("/chat/session", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert data["user_id"] == 1


def test_send_message_and_bot_reply():
    headers = get_auth_headers()
    session_id = client.post("/chat/session", headers=headers).json()["id"]

    msg_res = client.post(
        "/chat/message",
        json={"session_id": session_id, "text": "Где мой заказ?"},
        headers=headers,
    )
    assert msg_res.status_code == 200
    data = msg_res.json()
    assert data["user_message"]["text"] == "Где мой заказ?"
    assert "заказ" in data["bot_message"]["text"].lower()


def test_get_chat_history():
    headers = get_auth_headers()
    session_id = client.post("/chat/session", headers=headers).json()["id"]

    client.post(
        "/chat/message",
        json={"session_id": session_id, "text": "Хочу оформить возврат"},
        headers=headers,
    )
    history_res = client.get(f"/chat/history/{session_id}", headers=headers)

    assert history_res.status_code == 200
    messages = history_res.json()
    assert len(messages) == 2
    assert messages[0]["sender"] == "user"
    assert messages[1]["sender"] == "bot"


def test_unauthorized_access():
    response = client.post("/chat/session")
    assert response.status_code == 401


def test_blank_message_validation():
    headers = get_auth_headers()
    session_id = client.post("/chat/session", headers=headers).json()["id"]

    response = client.post(
        "/chat/message",
        json={"session_id": session_id, "text": "   "},
        headers=headers,
    )
    assert response.status_code == 422


def test_missing_session_returns_404():
    headers = get_auth_headers()
    response = client.get("/chat/history/9999", headers=headers)
    assert response.status_code == 404


def test_other_user_forbidden():
    headers_first = get_auth_headers("user_one", "pass1234")
    headers_second = get_auth_headers("user_two", "pass1234")
    session_id = client.post("/chat/session", headers=headers_first).json()["id"]

    response = client.get(f"/chat/history/{session_id}", headers=headers_second)
    assert response.status_code == 403
