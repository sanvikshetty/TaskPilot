from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from week3.app.database import Base, get_db
from week3.app.main import app

TEST_ENGINE = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestingSession = sessionmaker(bind=TEST_ENGINE, autoflush=False, autocommit=False)


def override_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_db
client = TestClient(app)


def setup_function():
    Base.metadata.drop_all(bind=TEST_ENGINE)
    Base.metadata.create_all(bind=TEST_ENGINE)


def register_and_login():
    data = {"username": "test_user", "email": "test@example.com", "password": "StrongPass123"}
    assert client.post("/auth/register", json=data).status_code == 201
    token = client.post("/auth/login", json=data).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_auth_and_profile():
    headers = register_and_login()
    response = client.get("/users/me", headers=headers)
    assert response.status_code == 200
    assert response.json()["username"] == "test_user"


def test_post_crud_search_and_pagination():
    headers = register_and_login()
    for index in range(3):
        response = client.post("/posts", json={"title": f"Blog {index}", "content": "API testing"}, headers=headers)
        assert response.status_code == 201
    page = client.get("/posts", params={"page": 1, "page_size": 2, "search": "Blog"}).json()
    assert page["total"] == 3 and page["pages"] == 2 and len(page["items"]) == 2
    post_id = page["items"][0]["id"]
    assert client.get(f"/posts/{post_id}").status_code == 200
    assert client.patch(f"/posts/{post_id}", json={"title": "Changed title"}, headers=headers).status_code == 200
    assert client.delete(f"/posts/{post_id}", headers=headers).status_code == 204
    assert client.get(f"/posts/{post_id}").status_code == 404


def test_comments_and_likes():
    headers = register_and_login()
    post = client.post("/posts", json={"title": "A post", "content": "Body"}, headers=headers).json()
    post_id = post["id"]
    assert client.post(f"/posts/{post_id}/comments", json={"content": "Nice"}, headers=headers).status_code == 201
    assert len(client.get(f"/posts/{post_id}/comments").json()) == 1
    assert client.post(f"/posts/{post_id}/like", headers=headers).status_code == 201
    assert client.get(f"/posts/{post_id}/likes").json()["likes"] == 1
    assert client.post(f"/posts/{post_id}/like", headers=headers).status_code == 409
    assert client.delete(f"/posts/{post_id}/like", headers=headers).status_code == 204


def test_validation_and_authentication():
    assert client.post("/posts", json={"title": "No token", "content": "x"}).status_code == 401
    invalid = client.post("/auth/register", json={"username": "x", "email": "bad", "password": "123"})
    assert invalid.status_code == 422
