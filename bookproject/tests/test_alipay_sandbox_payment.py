from uuid import uuid4

from fastapi.testclient import TestClient
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from main import app


def _private_key_text() -> str:
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    return pem.decode("utf-8")


def _register_activate_login(client: TestClient) -> tuple[str, dict[str, str]]:
    suffix = uuid4().hex[:8]
    registered = client.post(
        "/users/register",
        json={
            "loginname": f"alipay-user-{suffix}",
            "loginpass": "pass",
            "email": f"alipay-user-{suffix}@example.com",
        },
    ).json()
    client.post("/users/activate", json={"activationCode": registered["activationCode"]})
    logged_in = client.post("/users/login", json={"loginname": f"alipay-user-{suffix}", "loginpass": "pass"}).json()
    return logged_in["uid"], {"Authorization": f"Bearer {logged_in['accessToken']}"}


def _create_order(client: TestClient) -> tuple[str, str, dict[str, str]]:
    uid, headers = _register_activate_login(client)
    book = client.get("/books").json()["items"][0]
    cart_item = client.post(
        "/cart/items",
        json={"uid": uid, "bid": book["bid"], "quantity": 1},
        headers=headers,
    ).json()
    order = client.post(
        "/orders",
        json={"uid": uid, "cartItemIds": [cart_item["cartItemId"]], "address": "Sandbox Road 1"},
        headers=headers,
    ).json()
    return uid, order["oid"], headers


def _login_admin(client: TestClient) -> str:
    response = client.post("/admin/login", json={"adminname": "admin", "adminpwd": "admin123"})
    return response.json()["adminId"]


def test_member_can_create_alipay_sandbox_page_pay_url(monkeypatch):
    monkeypatch.setenv("ALIPAY_APP_ID", "2021000122610000")
    monkeypatch.setenv("ALIPAY_APP_PRIVATE_KEY", _private_key_text())
    monkeypatch.setenv("ALIPAY_ENABLE_REMOTE_CALL", "false")
    client = TestClient(app)
    uid, order_id, headers = _create_order(client)

    response = client.post(f"/orders/{order_id}/alipay/pay", json={"uid": uid}, headers=headers)

    assert response.status_code == 200
    payload = response.json()
    assert payload["orderId"] == order_id
    assert payload["gateway"] == "https://openapi-sandbox.dl.alipaydev.com/gateway.do"
    assert "alipay.trade.page.pay" in payload["payUrl"]
    assert "FAST_INSTANT_TRADE_PAY" in payload["payUrl"]
    assert "sign=" in payload["payUrl"]


def test_admin_can_refund_paid_order_in_sandbox_mode(monkeypatch):
    monkeypatch.setenv("ALIPAY_APP_ID", "2021000122610000")
    monkeypatch.setenv("ALIPAY_APP_PRIVATE_KEY", _private_key_text())
    monkeypatch.setenv("ALIPAY_ENABLE_REMOTE_CALL", "false")
    client = TestClient(app)
    admin_id = _login_admin(client)
    uid, order_id, headers = _create_order(client)
    paid = client.post(f"/orders/{order_id}/pay", json={"uid": uid}, headers=headers)
    assert paid.json()["status"] == 2

    response = client.post(
        f"/admin/orders/{order_id}/refund",
        json={"adminId": admin_id, "reason": "sandbox refund test"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["order"]["status"] == 6
    assert payload["refund"]["mode"] == "sandbox-local"
    assert payload["refund"]["request"]["method"] == "alipay.trade.refund"
