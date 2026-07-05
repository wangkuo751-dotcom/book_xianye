from pathlib import Path


SRC = Path(__file__).resolve().parents[2] / "bookstore_frontend" / "src"


def test_member_order_detail_exposes_alipay_payment_entry():
    source = (SRC / "pages" / "member" / "order-detail.vue").read_text(encoding="utf-8")
    api = (SRC / "common" / "api.js").read_text(encoding="utf-8")

    assert "支付宝沙箱支付" in source
    assert "alipayPay(orderId, uid)" in api
    assert "/alipay/pay" in api


def test_admin_order_pages_expose_refund_entry_and_status():
    list_source = (SRC / "pages" / "admin" / "orders.vue").read_text(encoding="utf-8")
    detail_source = (SRC / "pages" / "admin" / "order-detail.vue").read_text(encoding="utf-8")
    api = (SRC / "common" / "api.js").read_text(encoding="utf-8")

    assert "退款" in list_source
    assert "退款" in detail_source
    assert "已退款" in list_source
    assert "已退款" in detail_source
    assert "refundOrder(orderId, data)" in api
    assert "/refund" in api
