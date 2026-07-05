from uuid import uuid4

from fastapi.testclient import TestClient

from main import app


def _login_admin(client: TestClient) -> str:
    response = client.post(
        "/admin/login",
        json={"adminname": "admin", "adminpwd": "admin123"},
    )
    assert response.status_code == 200
    return response.json()["adminId"]


def _create_paid_order(client: TestClient) -> tuple[str, str]:
    suffix = uuid4().hex[:8]
    register_response = client.post(
        "/users/register",
        json={
            "loginname": f"admin-order-user-{suffix}",
            "loginpass": "pass",
            "email": f"admin-order-user-{suffix}@example.com",
        },
    )
    user = register_response.json()
    client.post("/users/activate", json={"activationCode": user["activationCode"]})
    uid = user["uid"]
    login = client.post(
        "/users/login",
        json={"loginname": f"admin-order-user-{suffix}", "loginpass": "pass"},
    ).json()
    headers = {"Authorization": f"Bearer {login['accessToken']}"}
    book = client.get("/books").json()["items"][0]
    cart_item = client.post(
        "/cart/items",
        json={"uid": uid, "bid": book["bid"], "quantity": 1},
        headers=headers,
    ).json()
    order = client.post(
        "/orders",
        json={
            "uid": uid,
            "cartItemIds": [cart_item["cartItemId"]],
            "address": "Backend Street 1",
        },
        headers=headers,
    ).json()
    client.post(f"/orders/{order['oid']}/pay", json={"uid": uid}, headers=headers)
    return uid, order["oid"]


def test_admin_can_manage_categories_and_books():
    client = TestClient(app)
    admin_id = _login_admin(client)

    root_response = client.post(
        "/admin/categories/root",
        json={"adminId": admin_id, "cname": "Computer Science", "desc": "CS books", "orderBy": 10},
    )
    assert root_response.status_code == 201
    root = root_response.json()

    child_response = client.post(
        "/admin/categories/children",
        json={
            "adminId": admin_id,
            "pid": root["cid"],
            "cname": "Databases",
            "desc": "Database books",
            "orderBy": 11,
        },
    )
    assert child_response.status_code == 201
    child = child_response.json()

    edit_category = client.put(
        f"/admin/categories/{child['cid']}",
        json={"adminId": admin_id, "cname": "Database Systems", "desc": "DB books", "orderBy": 12},
    )
    assert edit_category.status_code == 200
    assert edit_category.json()["cname"] == "Database Systems"

    add_book = client.post(
        "/admin/books",
        json={
            "adminId": admin_id,
            "bname": "Database Internals",
            "author": "Alex Petrov",
            "price": 120,
            "currPrice": 96,
            "discount": 8,
            "press": "O'Reilly",
            "edition": 1,
            "pageNum": 400,
            "wordNum": 300000,
            "printtime": "2024-01-01",
            "booksize": 16,
            "paper": "offset paper",
            "cid": child["cid"],
            "image_w": "/images/db-large.jpg",
            "image_b": "/images/db-small.jpg",
            "orderBy": 20,
        },
    )
    assert add_book.status_code == 201
    book = add_book.json()

    filtered_books = client.get("/admin/books", params={"category_id": child["cid"], "author": "Alex"})
    assert filtered_books.status_code == 200
    assert filtered_books.json()["total"] == 1

    edit_book = client.put(
        f"/admin/books/{book['bid']}",
        json={"adminId": admin_id, "bname": "Database Internals Revised", "currPrice": 88},
    )
    assert edit_book.status_code == 200
    assert edit_book.json()["bname"] == "Database Internals Revised"
    assert edit_book.json()["currPrice"] == 88

    delete_book = client.delete(f"/admin/books/{book['bid']}", params={"adminId": admin_id})
    assert delete_book.status_code == 204

    delete_child = client.delete(f"/admin/categories/{child['cid']}", params={"adminId": admin_id})
    assert delete_child.status_code == 204
    delete_root = client.delete(f"/admin/categories/{root['cid']}", params={"adminId": admin_id})
    assert delete_root.status_code == 204

    logout = client.post("/admin/logout", json={"adminId": admin_id})
    assert logout.status_code == 200


def test_admin_can_manage_book_chapters():
    client = TestClient(app)
    admin_id = _login_admin(client)
    book = client.get("/admin/books").json()["items"][0]

    add_chapter = client.post(
        f"/admin/books/{book['bid']}/chapters",
        json={
            "adminId": admin_id,
            "title": "雨后书页",
            "content": "窗外下过一场雨，纸页有很轻的木香。",
            "sourceUrl": "https://example.com/rain-page",
            "orderBy": 99,
        },
    )
    assert add_chapter.status_code == 201
    chapter = add_chapter.json()
    assert chapter["title"] == "雨后书页"
    assert chapter["wordCount"] == len("窗外下过一场雨，纸页有很轻的木香。")

    chapters = client.get(f"/admin/books/{book['bid']}/chapters")
    assert chapters.status_code == 200
    assert chapters.json()["bname"] == book["bname"]
    assert any(item["chapterId"] == chapter["chapterId"] for item in chapters.json()["items"])
    listed = next(item for item in chapters.json()["items"] if item["chapterId"] == chapter["chapterId"])
    assert listed["content"] == "窗外下过一场雨，纸页有很轻的木香。"

    edit_chapter = client.put(
        f"/admin/books/{book['bid']}/chapters/{chapter['chapterId']}",
        json={
            "adminId": admin_id,
            "title": "雨后书页 修订",
            "content": "窗外雨停了，读者把书签放回章节末尾。",
            "orderBy": 7,
        },
    )
    assert edit_chapter.status_code == 200
    assert edit_chapter.json()["title"] == "雨后书页 修订"
    assert edit_chapter.json()["orderBy"] == 7

    chapter_detail = client.get(f"/admin/books/{book['bid']}/chapters/{chapter['chapterId']}")
    assert chapter_detail.status_code == 200
    assert chapter_detail.json()["content"] == "窗外雨停了，读者把书签放回章节末尾。"

    delete_chapter = client.delete(
        f"/admin/books/{book['bid']}/chapters/{chapter['chapterId']}",
        params={"adminId": admin_id},
    )
    assert delete_chapter.status_code == 204

    missing_chapter = client.get(f"/admin/books/{book['bid']}/chapters/{chapter['chapterId']}")
    assert missing_chapter.status_code == 404


def test_admin_can_ship_and_cancel_orders():
    client = TestClient(app)
    admin_id = _login_admin(client)
    uid, order_id = _create_paid_order(client)

    orders = client.get("/admin/orders", params={"status": 2})
    assert orders.status_code == 200
    assert any(order["oid"] == order_id for order in orders.json()["items"])

    detail = client.get(f"/admin/orders/{order_id}")
    assert detail.status_code == 200
    assert detail.json()["uid"] == uid

    shipped = client.post(f"/admin/orders/{order_id}/ship", json={"adminId": admin_id})
    assert shipped.status_code == 200
    assert shipped.json()["status"] == 3

    cancel_shipped = client.post(f"/admin/orders/{order_id}/cancel", json={"adminId": admin_id})
    assert cancel_shipped.status_code == 409

    _, cancellable_order_id = _create_paid_order(client)
    cancelled = client.post(f"/admin/orders/{cancellable_order_id}/cancel", json={"adminId": admin_id})
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == 5


def test_admin_login_rejects_bad_password():
    client = TestClient(app)

    response = client.post(
        "/admin/login",
        json={"adminname": "admin", "adminpwd": "wrong"},
    )

    assert response.status_code == 401
