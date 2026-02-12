import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db

SQLALCHEMY_TEST_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_TEST_URL, connect_args={"check_same_thread": False})
TestSession = sessionmaker(engine, expire_on_commit=False)


def override_get_db():
    with TestSession() as session:
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


client = TestClient(app)


def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200


def test_create_transaction():
    resp = client.post("/api/transactions", json={
        "account_id": 1, "amount": 100.0, "type": "deposit",
    })
    assert resp.status_code == 201
    assert resp.json()["amount"] == 100.0


def test_list_transactions():
    client.post("/api/transactions", json={"account_id": 1, "amount": 50.0, "type": "deposit"})
    resp = client.get("/api/transactions")
    assert resp.status_code == 200
    assert len(resp.json()) >= 1


def test_idempotency():
    data = {"account_id": 1, "amount": 200.0, "type": "payment"}
    r1 = client.post("/api/transactions", json=data, headers={"Idempotency-Key": "key-1"})
    r2 = client.post("/api/transactions", json=data, headers={"Idempotency-Key": "key-1"})
    assert r1.json()["id"] == r2.json()["id"]


def test_paypal_create():
    r = client.post("/api/transactions", json={"account_id": 1, "amount": 50.0, "type": "payment"})
    tx_id = r.json()["id"]
    resp = client.post("/payments/paypal/create", json={"transaction_id": tx_id})
    assert resp.status_code == 200
    assert resp.json()["status"] == "created"
