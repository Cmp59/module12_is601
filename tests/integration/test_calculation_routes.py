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


def test_create_calculation(client):
    response = client.post("/calculations", json={
        "a": 10.0,
        "b": 5.0,
        "type": "Add",
        "user_id": None
    })
    assert response.status_code == 201
    assert response.json()["result"] == 15.0
    assert response.json()["a"] == 10.0
    assert response.json()["b"] == 5.0


def test_get_all_calculations(client):
    client.post("/calculations", json={"a": 10.0, "b": 5.0, "type": "Add", "user_id": None})
    client.post("/calculations", json={"a": 20.0, "b": 10.0, "type": "Sub", "user_id": None})
    
    response = client.get("/calculations")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_single_calculation(client):
    create_response = client.post("/calculations", json={
        "a": 10.0,
        "b": 5.0,
        "type": "Add",
        "user_id": None
    })
    calc_id = create_response.json()["id"]
    
    response = client.get(f"/calculations/{calc_id}")
    assert response.status_code == 200
    assert response.json()["id"] == calc_id
    assert response.json()["result"] == 15.0


def test_get_nonexistent_calculation(client):
    response = client.get("/calculations/999")
    assert response.status_code == 404
    assert "not found" in response.json()["error"].lower()


def test_update_calculation(client):
    create_response = client.post("/calculations", json={
        "a": 10.0,
        "b": 5.0,
        "type": "Add",
        "user_id": None
    })
    calc_id = create_response.json()["id"]
    
    response = client.put(f"/calculations/{calc_id}", json={
        "a": 20.0,
        "b": 10.0,
        "type": "Multiply",
        "user_id": None
    })
    assert response.status_code == 200
    assert response.json()["result"] == 200.0
    assert response.json()["type"] == "Multiply"


def test_update_nonexistent_calculation(client):
    response = client.put("/calculations/999", json={
        "a": 10.0,
        "b": 5.0,
        "type": "Add",
        "user_id": None
    })
    assert response.status_code == 404


def test_delete_calculation(client):
    create_response = client.post("/calculations", json={
        "a": 10.0,
        "b": 5.0,
        "type": "Add",
        "user_id": None
    })
    calc_id = create_response.json()["id"]
    
    response = client.delete(f"/calculations/{calc_id}")
    assert response.status_code == 204
    
    get_response = client.get(f"/calculations/{calc_id}")
    assert get_response.status_code == 404


def test_delete_nonexistent_calculation(client):
    response = client.delete("/calculations/999")
    assert response.status_code == 404


def test_divide_by_zero_validation(client):
    response = client.post("/calculations", json={
        "a": 10.0,
        "b": 0.0,
        "type": "Divide",
        "user_id": None
    })
    assert response.status_code == 422


def test_invalid_calculation_type(client):
    response = client.post("/calculations", json={
        "a": 10.0,
        "b": 5.0,
        "type": "InvalidType",
        "user_id": None
    })
    assert response.status_code == 422


def test_subtract_calculation(client):
    response = client.post("/calculations", json={
        "a": 10.0,
        "b": 3.0,
        "type": "Sub",
        "user_id": None
    })
    assert response.status_code == 201
    assert response.json()["result"] == 7.0


def test_multiply_calculation(client):
    response = client.post("/calculations", json={
        "a": 10.0,
        "b": 5.0,
        "type": "Multiply",
        "user_id": None
    })
    assert response.status_code == 201
    assert response.json()["result"] == 50.0


def test_divide_calculation(client):
    response = client.post("/calculations", json={
        "a": 10.0,
        "b": 2.0,
        "type": "Divide",
        "user_id": None
    })
    assert response.status_code == 201
    assert response.json()["result"] == 5.0
