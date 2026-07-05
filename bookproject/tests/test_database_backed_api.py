from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.models import CartItem, Order, OrderItem, User
from main import app


def test_api_persists_member_cart_and_order_to_database():
    client = TestClient(app)

    user_response = client.post(
        "/users/register",
        json={
            "loginname": "db-user",
            "loginpass": "pass",
            "email": "db-user@example.com",
        },
    )
    assert user_response.status_code == 201
    user = user_response.json()
    client.post("/users/activate", json={"activationCode": user["activationCode"]})
    login = client.post("/users/login", json={"loginname": "db-user", "loginpass": "pass"}).json()
    headers = {"Authorization": f"Bearer {login['accessToken']}"}

    book = client.get("/books").json()["items"][0]
    cart_item = client.post(
        "/cart/items",
        json={"uid": user["uid"], "bid": book["bid"], "quantity": 2},
        headers=headers,
    ).json()
    order = client.post(
        "/orders",
        json={
            "uid": user["uid"],
            "cartItemIds": [cart_item["cartItemId"]],
            "address": "Database Road 1",
        },
        headers=headers,
    ).json()

    db = SessionLocal()
    try:
        assert db.get(User, user["uid"]).loginname == "db-user"
        assert db.get(CartItem, cart_item["cartItemId"]) is None
        assert db.get(Order, order["oid"]).total > 0
        assert db.query(OrderItem).filter_by(oid=order["oid"]).count() == 1
    finally:
        db.close()
