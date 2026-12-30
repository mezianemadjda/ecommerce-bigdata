import json
from concurrent.futures import ThreadPoolExecutor

import pytest

import config

SHIPPING = {"fullName": "Test", "address": "1 rue A", "city": "Alger", "postalCode": "16000"}


def order(client, headers, *lines):
    return client.post("/orders", headers=headers,
                       json={"items": [{"productId": p, "quantity": q} for p, q in lines], "shipping": SHIPPING})


# ---------- Catalogue ----------

def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_categories_and_products(client):
    assert len(client.get("/categories").json()) == 5
    products = client.get("/products").json()
    assert [p["id"] for p in products[:3]] == ["p1", "p2", "p3"] and len(products) == 20


def test_filter_and_search(client):
    assert len(client.get("/products", params={"category": "sport"}).json()) == 4
    assert [p["id"] for p in client.get("/products", params={"search": "CLAVIER"}).json()] == ["p4"]
    assert client.get("/products", params={"search": "%"}).json() == []  # % est un caractère ordinaire
    assert client.get("/products", params={"search": "' OR 1=1 --"}).json() == []


def test_product_detail_and_404(client):
    assert client.get("/products/p4").json()["price"] == 89.0
    response = client.get("/products/inconnu")
    assert response.status_code == 404 and response.json()["detail"] == "Produit introuvable"


# ---------- Authentification ----------

def test_register_then_login(client, sql):
    data = {"name": "Nadia", "email": " Nadia@Test.fr ", "password": "secret123"}
    response = client.post("/auth/register", json=data)
    assert response.status_code == 201 and response.json()["user"]["email"] == "nadia@test.fr"
    assert "password" not in json.dumps(response.json())
    assert client.post("/auth/register", json=data).status_code == 409
    assert client.post("/auth/login", json={"email": "nadia@test.fr", "password": "secret123"}).status_code == 200
    stored = sql("SELECT password_hash FROM users WHERE email = 'nadia@test.fr'")[0][0]
    assert "secret123" not in stored


@pytest.mark.parametrize("email,password", [("demo@boutique.fr", "mauvais"), ("x@y.fr", "demo123")])
def test_login_refused(client, email, password):
    response = client.post("/auth/login", json={"email": email, "password": password})
    assert response.status_code == 401
    assert response.json()["detail"] == "Email ou mot de passe incorrect"


def test_invalid_data_gives_readable_message(client):
    response = client.post("/auth/register", json={"name": "A", "email": "faux", "password": "1"})
    assert response.status_code == 422
    assert response.json()["detail"] == "Données invalides : email, password"


# ---------- Commandes ----------

def test_order_uses_server_price_and_token_user(client, account, sql):
    user, headers = account
    response = client.post("/orders", headers=headers, json={
        "userId": "quelqu-un-d-autre", "shipping": SHIPPING,
        "items": [{"productId": "p4", "quantity": 2, "price": 0.01, "name": "x"}]})
    body = response.json()
    assert response.status_code == 201
    assert body["total"] == 178.0 and body["userId"] == user["id"]
    assert sql("SELECT stock FROM products WHERE id = 'p4'")[0][0] == 16
    assert sql("SELECT count(*) FROM order_items")[0][0] == 1


def test_order_requires_login(client):
    assert order(client, {}, ("p1", 1)).status_code == 401
    assert order(client, {"Authorization": "Bearer faux"}, ("p1", 1)).status_code == 401


def test_order_is_all_or_nothing(client, account, sql):
    _, headers = account
    response = order(client, headers, ("p1", 1), ("p2", 999))
    assert response.status_code == 409 and "Stock insuffisant" in response.json()["detail"]
    assert order(client, headers, ("p1", 1), ("zz", 1)).status_code == 404
    assert sql("SELECT stock FROM products WHERE id = 'p1'")[0][0] == 25
    assert sql("SELECT count(*) FROM orders")[0][0] == 0


def test_same_product_twice_cannot_exceed_stock(client, account):
    _, headers = account
    assert order(client, headers, ("p10", 6), ("p10", 6)).status_code == 409


def test_concurrent_orders_never_oversell(client, account, sql):
    _, headers = account
    with ThreadPoolExecutor(8) as executor:  # stock de p10 : 10
        codes = list(executor.map(lambda _: order(client, headers, ("p10", 3)).status_code, range(8)))
    assert codes.count(201) == 3 and codes.count(409) == 5
    assert sql("SELECT stock FROM products WHERE id = 'p10'")[0][0] == 1


def test_empty_order_refused(client, account):
    assert order(client, account[1]).status_code == 422


# ---------- Recommandations ----------

def test_similar_products(client):
    ids = [p["id"] for p in client.get("/recommendations", params={"product_id": "p1"}).json()]
    assert ids == ["p4", "p3", "p2"]


def test_personal_recommendations_only_for_owner(client, account, sql):
    user, headers = account
    sql("INSERT INTO recommendations VALUES (%s, 'p16', 1, 0.9), (%s, 'p8', 2, 0.5)", (user["id"],) * 2)
    sql("INSERT INTO popular_products VALUES ('p19', 10)")
    params = {"user_id": user["id"], "limit": 4}
    mine = [p["id"] for p in client.get("/recommendations", params=params, headers=headers).json()]
    other = [p["id"] for p in client.get("/recommendations", params=params).json()]
    assert mine[:3] == ["p16", "p8", "p19"] and len(mine) == 4
    assert other[0] == "p19"


def test_recommendations_without_analytics(client):
    assert [p["id"] for p in client.get("/recommendations").json()][0] == "p13"  # mieux noté


# ---------- Événements (T14) ----------

EVENT = {"event_type": "view", "user_id": None, "session_id": "s1", "product_id": "p1",
         "quantity": 1, "price": 79.9, "order_id": None, "timestamp": "2026-12-30T10:00:00.000Z"}


def lines():
    return [json.loads(x) for f in config.INCOMING.glob("*.jsonl") for x in f.read_text().splitlines()]


def test_each_event_is_one_line(client):
    for kind in ("view", "add_to_cart", "purchase"):
        extra = {"order_id": "o1"} if kind == "purchase" else {}
        assert client.post("/events", json={**EVENT, "event_type": kind, **extra}).status_code == 201
    assert [e["event_type"] for e in lines()] == ["view", "add_to_cart", "purchase"]


def test_concurrent_events_stay_on_separate_lines(client):
    with ThreadPoolExecutor(8) as executor:
        list(executor.map(lambda i: client.post("/events", json={**EVENT, "session_id": f"s{i}"}), range(100)))
    assert len({e["session_id"] for e in lines()}) == 100


@pytest.mark.parametrize("change", [{"event_type": "click"}, {"quantity": 0}, {"price": -1},
                                    {"event_type": "purchase"}, {"email": "a@b.fr"}])
def test_bad_event_is_rejected_and_not_written(client, change):
    assert client.post("/events", json={**EVENT, **change}).status_code == 422
    assert lines() == []
