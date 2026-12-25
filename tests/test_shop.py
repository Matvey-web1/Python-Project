"""Интеграционные тесты на выделенной БД PostgreSQL с Redis и живым worker."""

import os
import time
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.auth.service import hasher
from app.db import Session, cache, engine
from app.main import app
from app.models import User

PASSWORD = "Example-test-only-127!"


@pytest.fixture
def client():
    if not engine.url.database.endswith("_test"):
        pytest.fail("Запускайте тесты в отдельной БД с суффиксом _test")
    cache.delete("login:testclient")
    with TestClient(app) as c:
        yield c


def auth(c, admin=False):
    email = f"u{uuid4().hex}@example.com"
    body = {"email": email, "password": PASSWORD}
    response = c.post("/auth/register", json=body)
    assert response.status_code == 201 and response.json()["role"] == "customer"
    if admin:
        with Session.begin() as db:
            db.get(User, response.json()["id"]).role = "admin"
    result = c.post("/auth/login", data={"username": email, "password": PASSWORD})
    assert result.status_code == 200
    return {"Authorization": "Bearer " + result.json()["access_token"]}


def product(c, admin):
    data = {
        "name": "Панама",
        "category": "Головные уборы",
        "color": "Графит",
        "image": "p5",
        "description": "Хлопок",
        "price": 1400,
        "sizes": {"M": 3},
    }
    r = c.post("/products", headers=admin, json=data)
    assert r.status_code == 201
    return r.json()


def cart(pid, qty=2):
    return {
        "request_id": str(uuid4()),
        "items": [{"product_id": pid, "size": "M", "quantity": qty}],
    }


def test_docs(client):
    for path in ["/docs", "/redoc", "/health"]:
        assert client.get(path).status_code == 200
    spec = client.get("/openapi.json").json()
    assert (
        spec["components"]["securitySchemes"]["OAuth2PasswordBearer"]["flows"][
            "password"
        ]["tokenUrl"]
        == "/auth/login"
    )


def test_registration_and_password_hash(client):
    h = auth(client)
    me = client.get("/auth/me", headers=h).json()
    assert set(me) == {"id", "email", "role"}
    with Session() as db:
        raw = db.get(User, me["id"]).password_hash
        assert raw != PASSWORD and hasher.verify(raw, PASSWORD)
    data = {"email": me["email"].upper(), "password": PASSWORD}
    assert client.post("/auth/register", json=data).status_code == 409
    assert (
        client.post("/auth/register", json={**data, "role": "admin"}).status_code == 422
    )


def test_access(client):
    h = auth(client)
    for url in ("/orders/manage", "/products/manage"):
        assert client.get(url).status_code == 401
        assert client.get(url, headers=h).status_code == 403
    assert client.delete("/products/1", headers=h).status_code == 403
    assert (
        client.get("/orders", headers={"Authorization": "Bearer invalid"}).status_code
        == 401
    )


def test_cors(client):
    allowed = os.getenv("CORS_ORIGINS", "http://localhost:8000").split(",")[0]
    for origin, expected in [(allowed, 200), ("https://other.invalid", 400)]:
        r = client.options(
            "/auth/login",
            headers={"Origin": origin, "Access-Control-Request-Method": "POST"},
        )
        assert r.status_code == expected
        assert r.headers.get("access-control-allow-origin") == (
            origin if expected == 200 else None
        )


def test_login_rate_limit(client):
    data = {"username": "absent@example.com", "password": "unavailable"}
    for _ in range(10):
        assert client.post("/auth/login", data=data).status_code == 401
    assert client.post("/auth/login", data=data).status_code == 429


def test_catalog_crud(client):
    admin = auth(client, True)
    p = product(client, admin)
    path = "/products/" + str(p.pop("id"))
    p["price"] = 2000
    assert client.put(path, headers=admin, json=p).json()["price"] == 2000
    assert client.put(path, headers=admin, json=p).status_code == 409
    assert client.delete(path, headers=admin).status_code == 204
    assert client.get(path).status_code == 404


def test_atomic_checkout(client):
    pid = product(client, auth(client, True))["id"]
    h = auth(client)
    data = cart(pid)
    assert (
        client.post("/orders", headers=h, json={**data, "total": 1}).status_code == 422
    )
    assert client.post("/orders", headers=h, json=cart(pid, 4)).status_code == 409
    data["items"].append({"product_id": pid, "size": "XL", "quantity": 1})
    assert client.post("/orders", headers=h, json=data).status_code == 409
    assert client.get(f"/products/{pid}").json()["sizes"]["M"] == 3


def test_confirmation_and_privacy(client):
    customer = auth(client)
    pid = product(client, auth(client, True))["id"]
    data = cart(pid)
    created = client.post("/orders", json=data, headers=customer)
    assert created.status_code == 201 and created.json()["total"] == 2800
    oid = created.json()["id"]
    assert client.post("/orders", json=data, headers=customer).json()["id"] == oid
    assert client.get(f"/products/{pid}").json()["sizes"]["M"] == 1
    assert client.get(f"/orders/{oid}", headers=auth(client)).status_code == 404
    for _ in range(80):
        record = client.get(f"/orders/{oid}", headers=customer).json()
        if record["confirmation"]:
            break
        time.sleep(0.25)
    assert record["confirmation"] and "2800" in record["confirmation"]


def test_cancel_restores_stock(client):
    admin, customer = auth(client, True), auth(client)
    pid = product(client, admin)["id"]
    order = client.post("/orders", json=cart(pid), headers=customer).json()
    path = "/orders/" + str(order["id"])
    body = {"status": "cancelled"}
    assert client.patch(path, json=body, headers=customer).status_code == 403
    assert client.patch(path, json=body, headers=admin).status_code == 200
    assert client.patch(path, json=body, headers=admin).status_code == 409
    assert client.get(f"/products/{pid}").json()["sizes"]["M"] == 3


def test_parallel_checkout(client):
    from concurrent.futures import ThreadPoolExecutor

    first, second = auth(client), auth(client)
    pid = product(client, auth(client, True))["id"]

    def buy(headers):
        with TestClient(app) as c:
            return c.post("/orders", json=cart(pid), headers=headers).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(buy, [first, second]))
    assert sorted(results) == [201, 409]
    assert client.get(f"/products/{pid}").json()["sizes"]["M"] == 1
