from fastapi.testclient import TestClient

from main import app


def _register_activate_login(client: TestClient, loginname: str, password: str = "pass") -> tuple[str, dict[str, str]]:
    registered = client.post(
        "/users/register",
        json={"loginname": loginname, "loginpass": password, "email": f"{loginname}@example.com"},
    ).json()
    client.post("/users/activate", json={"activationCode": registered["activationCode"]})
    logged_in = client.post("/users/login", json={"loginname": loginname, "loginpass": password}).json()
    return logged_in["uid"], {"Authorization": f"Bearer {logged_in['accessToken']}"}


def test_member_can_buy_and_confirm_books():
    client = TestClient(app)

    register_response = client.post(
        "/users/register",
        json={
            "loginname": "zhangsan",
            "loginpass": "old-pass",
            "email": "zhangsan@example.com",
        },
    )
    assert register_response.status_code == 201
    activation_code = register_response.json()["activationCode"]

    assert client.post("/users/activate", json={"activationCode": activation_code}).status_code == 200

    login_response = client.post(
        "/users/login",
        json={"loginname": "zhangsan", "loginpass": "old-pass"},
    )
    assert login_response.status_code == 200
    login_payload = login_response.json()
    uid = login_payload["uid"]
    headers = {"Authorization": f"Bearer {login_payload['accessToken']}"}

    categories_response = client.get("/categories")
    assert categories_response.status_code == 200
    categories = categories_response.json()
    assert len(categories) >= 2

    category_books_response = client.get("/books", params={"category_id": categories[0]["cid"]})
    assert category_books_response.status_code == 200
    category_books = category_books_response.json()
    assert category_books["total"] >= 1

    name_books_response = client.get("/books", params={"name": "Python"})
    assert name_books_response.status_code == 200
    assert name_books_response.json()["total"] >= 1

    conditional_books_response = client.get(
        "/books",
        params={"author": "Eric", "min_price": 50, "max_price": 120},
    )
    assert conditional_books_response.status_code == 200
    assert conditional_books_response.json()["total"] >= 1

    book = category_books["items"][0]
    detail_response = client.get(f"/books/{book['bid']}")
    assert detail_response.status_code == 200
    assert detail_response.json()["bid"] == book["bid"]

    add_response = client.post(
        "/cart/items",
        json={"uid": uid, "bid": book["bid"], "quantity": 2},
        headers=headers,
    )
    assert add_response.status_code == 201
    cart_item_id = add_response.json()["cartItemId"]

    cart_response = client.get("/cart", params={"uid": uid}, headers=headers)
    assert cart_response.status_code == 200
    assert cart_response.json()["totalQuantity"] == 2

    update_response = client.patch(f"/cart/items/{cart_item_id}", json={"uid": uid, "quantity": 3}, headers=headers)
    assert update_response.status_code == 200
    assert update_response.json()["quantity"] == 3

    order_response = client.post(
        "/orders",
        json={"uid": uid, "cartItemIds": [cart_item_id], "address": "Shanghai Road 1"},
        headers=headers,
    )
    assert order_response.status_code == 201
    order = order_response.json()
    assert order["status"] == 1
    assert order["total"] > 0

    assert client.get("/cart", params={"uid": uid}, headers=headers).json()["items"] == []

    orders_response = client.get("/orders", params={"uid": uid}, headers=headers)
    assert orders_response.status_code == 200
    assert orders_response.json()["total"] == 1

    detail_response = client.get(f"/orders/{order['oid']}", params={"uid": uid}, headers=headers)
    assert detail_response.status_code == 200
    assert detail_response.json()["items"][0]["bid"] == book["bid"]

    pay_response = client.post(f"/orders/{order['oid']}/pay", json={"uid": uid}, headers=headers)
    assert pay_response.status_code == 200
    assert pay_response.json()["status"] == 2

    confirm_too_early = client.post(f"/orders/{order['oid']}/confirm", json={"uid": uid}, headers=headers)
    assert confirm_too_early.status_code == 409

    shipment_response = client.post(f"/orders/{order['oid']}/ship", json={"uid": uid}, headers=headers)
    assert shipment_response.status_code == 200
    assert shipment_response.json()["status"] == 3

    confirm_response = client.post(f"/orders/{order['oid']}/confirm", json={"uid": uid}, headers=headers)
    assert confirm_response.status_code == 200
    assert confirm_response.json()["status"] == 4

    logout_response = client.post("/users/logout", json={"uid": uid}, headers=headers)
    assert logout_response.status_code == 200


def test_cart_supports_single_and_batch_delete():
    client = TestClient(app)
    uid, headers = _register_activate_login(client, "lisi")

    books = client.get("/books").json()["items"]
    first_item = client.post(
        "/cart/items",
        json={"uid": uid, "bid": books[0]["bid"], "quantity": 1},
        headers=headers,
    ).json()
    second_item = client.post(
        "/cart/items",
        json={"uid": uid, "bid": books[1]["bid"], "quantity": 1},
        headers=headers,
    ).json()

    delete_one = client.delete(f"/cart/items/{first_item['cartItemId']}", params={"uid": uid}, headers=headers)
    assert delete_one.status_code == 204
    assert len(client.get("/cart", params={"uid": uid}, headers=headers).json()["items"]) == 1

    delete_many = client.request(
        "DELETE",
        "/cart/items",
        json={"uid": uid, "cartItemIds": [second_item["cartItemId"]]},
        headers=headers,
    )
    assert delete_many.status_code == 204
    assert client.get("/cart", params={"uid": uid}, headers=headers).json()["items"] == []


def test_unactivated_user_cannot_login():
    client = TestClient(app)
    client.post(
        "/users/register",
        json={"loginname": "wangwu", "loginpass": "pass", "email": "wangwu@example.com"},
    )

    response = client.post("/users/login", json={"loginname": "wangwu", "loginpass": "pass"})

    assert response.status_code == 403
