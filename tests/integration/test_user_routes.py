import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from main import app


@pytest.fixture
def test_db():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    def override_get_db():
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()
    
    app.dependency_overrides[get_db] = override_get_db
    yield
    app.dependency_overrides.clear()


@pytest.fixture
def client(test_db):
    return TestClient(app)


def test_register_user(client):
    response = client.post("/users", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "password123"
    })
    assert response.status_code == 201
    assert response.json()["username"] == "testuser"
    assert response.json()["email"] == "test@example.com"


def test_login_success(client):
    client.post("/users", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "password123"
    })
    
    response = client.post("/users/login", json={
        "username": "testuser",
        "password": "password123"
    })
    assert response.status_code == 200
    assert response.json()["username"] == "testuser"


def test_login_invalid_password(client):
    client.post("/users", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "password123"
    })
    
    response = client.post("/users/login", json={
        "username": "testuser",
        "password": "wrongpassword"
    })
    assert response.status_code == 401
    assert "Invalid" in response.json()["error"]


def test_login_nonexistent_user(client):
    response = client.post("/users/login", json={
        "username": "nonexistent",
        "password": "password123"
    })
    assert response.status_code == 401


def test_duplicate_username(client):
    client.post("/users", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "password123"
    })
    
    response = client.post("/users", json={
        "username": "testuser",
        "email": "different@example.com",
        "password": "password456"
    })
    assert response.status_code == 409
