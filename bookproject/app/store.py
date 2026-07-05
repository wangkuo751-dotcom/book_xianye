from __future__ import annotations

from copy import deepcopy
from math import ceil
from uuid import uuid4

from fastapi import HTTPException


ORDER_UNPAID = 1
ORDER_PAID = 2
ORDER_SHIPPED = 3
ORDER_COMPLETED = 4
ORDER_CANCELLED = 5

BOOK_FIELDS = {
    "bname",
    "author",
    "price",
    "currPrice",
    "discount",
    "press",
    "edition",
    "pageNum",
    "wordNum",
    "printtime",
    "booksize",
    "paper",
    "cid",
    "image_w",
    "image_b",
    "orderBy",
}


class BookstoreStore:
    def __init__(self) -> None:
        self.users: dict[str, dict] = {}
        self.admins: dict[str, dict] = {
            "admin-1": {
                "adminId": "admin-1",
                "adminname": "admin",
                "adminpwd": "admin123",
                "loggedIn": False,
            }
        }
        self.categories: list[dict] = [
            {"cid": "cat-python", "cname": "Python", "pid": None, "desc": "Python books", "orderBy": 1},
            {"cid": "cat-web", "cname": "Web", "pid": None, "desc": "Web development books", "orderBy": 2},
        ]
        self.books: list[dict] = [
            {
                "bid": "book-python-fluent",
                "bname": "Fluent Python",
                "author": "Luciano Ramalho",
                "price": 108.00,
                "currPrice": 86.40,
                "discount": 8.0,
                "press": "O'Reilly",
                "edition": 2,
                "pageNum": 900,
                "wordNum": 600000,
                "printtime": "2024-01-01",
                "booksize": 16,
                "paper": "offset paper",
                "cid": "cat-python",
                "image_w": "/images/fluent-python-large.jpg",
                "image_b": "/images/fluent-python-small.jpg",
                "orderBy": 1,
            },
            {
                "bid": "book-python-eric",
                "bname": "Python Crash Course",
                "author": "Eric Matthes",
                "price": 98.00,
                "currPrice": 78.40,
                "discount": 8.0,
                "press": "No Starch Press",
                "edition": 3,
                "pageNum": 552,
                "wordNum": 420000,
                "printtime": "2023-02-01",
                "booksize": 16,
                "paper": "offset paper",
                "cid": "cat-python",
                "image_w": "/images/python-crash-course-large.jpg",
                "image_b": "/images/python-crash-course-small.jpg",
                "orderBy": 2,
            },
            {
                "bid": "book-fastapi-web",
                "bname": "FastAPI Web Development",
                "author": "Bill Lubanovic",
                "price": 89.00,
                "currPrice": 71.20,
                "discount": 8.0,
                "press": "O'Reilly",
                "edition": 1,
                "pageNum": 330,
                "wordNum": 260000,
                "printtime": "2024-05-01",
                "booksize": 16,
                "paper": "offset paper",
                "cid": "cat-web",
                "image_w": "/images/fastapi-large.jpg",
                "image_b": "/images/fastapi-small.jpg",
                "orderBy": 3,
            },
        ]
        self.cart_items: dict[str, dict] = {}
        self.orders: dict[str, dict] = {}

    def register(self, loginname: str, loginpass: str, email: str) -> dict:
        if any(user["loginname"] == loginname for user in self.users.values()):
            raise HTTPException(status_code=409, detail="loginname already exists")
        uid = self._new_id()
        user = {
            "uid": uid,
            "loginname": loginname,
            "loginpass": loginpass,
            "email": email,
            "status": False,
            "activationCode": self._new_id() + self._new_id(),
            "loggedIn": False,
        }
        self.users[uid] = user
        return self._public_user(user, include_activation=True)

    def activate(self, activation_code: str) -> dict:
        user = next((item for item in self.users.values() if item["activationCode"] == activation_code), None)
        if user is None:
            raise HTTPException(status_code=404, detail="activation code not found")
        user["status"] = True
        return self._public_user(user)

    def login(self, loginname: str, loginpass: str) -> dict:
        user = next((item for item in self.users.values() if item["loginname"] == loginname), None)
        if user is None or user["loginpass"] != loginpass:
            raise HTTPException(status_code=401, detail="invalid credentials")
        if not user["status"]:
            raise HTTPException(status_code=403, detail="user is not activated")
        user["loggedIn"] = True
        return self._public_user(user)

    def change_password(self, uid: str, old_password: str, new_password: str) -> dict:
        user = self._get_user(uid)
        if user["loginpass"] != old_password:
            raise HTTPException(status_code=401, detail="old password is incorrect")
        user["loginpass"] = new_password
        return self._public_user(user)

    def logout(self, uid: str) -> dict:
        self._get_user(uid)["loggedIn"] = False
        return {"message": "logged out"}

    def admin_login(self, adminname: str, adminpwd: str) -> dict:
        admin = next((item for item in self.admins.values() if item["adminname"] == adminname), None)
        if admin is None or admin["adminpwd"] != adminpwd:
            raise HTTPException(status_code=401, detail="invalid admin credentials")
        admin["loggedIn"] = True
        return self._public_admin(admin)

    def admin_logout(self, admin_id: str) -> dict:
        admin = self._get_admin(admin_id)
        admin["loggedIn"] = False
        return {"message": "admin logged out"}

    def list_categories(self) -> list[dict]:
        return sorted(deepcopy(self.categories), key=lambda item: item["orderBy"])

    def admin_add_category(self, admin_id: str, cname: str, desc: str, order_by: int, pid: str | None = None) -> dict:
        self._get_admin(admin_id)
        if pid is not None:
            self._get_category(pid)
        category = {"cid": self._new_id(), "cname": cname, "pid": pid, "desc": desc, "orderBy": order_by}
        self.categories.append(category)
        return deepcopy(category)

    def admin_update_category(self, admin_id: str, cid: str, updates: dict) -> dict:
        self._get_admin(admin_id)
        category = self._get_category(cid)
        for key in ("cname", "desc", "orderBy"):
            if key in updates and updates[key] is not None:
                category[key] = updates[key]
        return deepcopy(category)

    def admin_delete_category(self, admin_id: str, cid: str) -> None:
        self._get_admin(admin_id)
        self._get_category(cid)
        if any(category.get("pid") == cid for category in self.categories):
            raise HTTPException(status_code=409, detail="category has child categories")
        if any(book["cid"] == cid for book in self.books):
            raise HTTPException(status_code=409, detail="category has books")
        self.categories = [category for category in self.categories if category["cid"] != cid]

    def list_books(
        self,
        category_id: str | None = None,
        name: str | None = None,
        author: str | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
        page: int = 1,
        size: int = 10,
    ) -> dict:
        books = self.books
        if category_id:
            books = [book for book in books if book["cid"] == category_id]
        if name:
            books = [book for book in books if name.lower() in book["bname"].lower()]
        if author:
            books = [book for book in books if author.lower() in book["author"].lower()]
        if min_price is not None:
            books = [book for book in books if book["currPrice"] >= min_price]
        if max_price is not None:
            books = [book for book in books if book["currPrice"] <= max_price]
        books = sorted(books, key=lambda item: item["orderBy"])
        return self._paginate(books, page, size)

    def get_book(self, bid: str) -> dict:
        return deepcopy(self._get_book(bid))

    def admin_add_book(self, admin_id: str, data: dict) -> dict:
        self._get_admin(admin_id)
        self._get_category(data["cid"])
        book = {key: data[key] for key in BOOK_FIELDS}
        book["bid"] = self._new_id()
        self.books.append(book)
        return deepcopy(book)

    def admin_update_book(self, admin_id: str, bid: str, updates: dict) -> dict:
        self._get_admin(admin_id)
        book = self._get_book(bid)
        if updates.get("cid") is not None:
            self._get_category(updates["cid"])
        for key in BOOK_FIELDS:
            if key in updates and updates[key] is not None:
                book[key] = updates[key]
        return deepcopy(book)

    def admin_delete_book(self, admin_id: str, bid: str) -> None:
        self._get_admin(admin_id)
        self._get_book(bid)
        if any(item["bid"] == bid for order in self.orders.values() for item in order["items"]):
            raise HTTPException(status_code=409, detail="book appears in an order")
        self.books = [book for book in self.books if book["bid"] != bid]

    def add_cart_item(self, uid: str, bid: str, quantity: int) -> dict:
        self._get_user(uid)
        book = self._get_book(bid)
        existing = next((item for item in self.cart_items.values() if item["uid"] == uid and item["bid"] == bid), None)
        if existing:
            existing["quantity"] += quantity
            return self._cart_item_response(existing)
        cart_item_id = self._new_id()
        item = {"cartItemId": cart_item_id, "quantity": quantity, "bid": bid, "uid": uid, "orderBy": len(self.cart_items) + 1, "book": deepcopy(book)}
        self.cart_items[cart_item_id] = item
        return self._cart_item_response(item)

    def get_cart(self, uid: str) -> dict:
        self._get_user(uid)
        items = [self._cart_item_response(item) for item in sorted(self.cart_items.values(), key=lambda item: item["orderBy"]) if item["uid"] == uid]
        return {"uid": uid, "items": items, "totalQuantity": sum(item["quantity"] for item in items), "total": round(sum(item["subtotal"] for item in items), 2)}

    def update_cart_item(self, uid: str, cart_item_id: str, quantity: int) -> dict:
        item = self._get_cart_item(uid, cart_item_id)
        item["quantity"] = quantity
        return self._cart_item_response(item)

    def delete_cart_item(self, uid: str, cart_item_id: str) -> None:
        self._get_cart_item(uid, cart_item_id)
        del self.cart_items[cart_item_id]

    def delete_cart_items(self, uid: str, cart_item_ids: list[str]) -> None:
        for cart_item_id in cart_item_ids:
            self._get_cart_item(uid, cart_item_id)
        for cart_item_id in cart_item_ids:
            del self.cart_items[cart_item_id]

    def create_order(self, uid: str, cart_item_ids: list[str], address: str) -> dict:
        self._get_user(uid)
        cart_items = [self._get_cart_item(uid, cart_item_id) for cart_item_id in cart_item_ids]
        order_items = []
        for item in cart_items:
            book = item["book"]
            order_items.append({"orderItemId": self._new_id(), "quantity": item["quantity"], "subtotal": round(item["quantity"] * book["currPrice"], 2), "bid": book["bid"], "bname": book["bname"], "currPrice": book["currPrice"], "image_b": book["image_b"]})
        oid = self._new_id()
        order = {"oid": oid, "ordertime": "2026-07-02 00:00:00", "total": round(sum(item["subtotal"] for item in order_items), 2), "status": ORDER_UNPAID, "address": address, "uid": uid, "items": order_items}
        self.orders[oid] = order
        for cart_item_id in cart_item_ids:
            del self.cart_items[cart_item_id]
        return deepcopy(order)

    def list_orders(self, uid: str, order_status: int | None = None, page: int = 1, size: int = 10) -> dict:
        self._get_user(uid)
        orders = [order for order in self.orders.values() if order["uid"] == uid]
        if order_status is not None:
            orders = [order for order in orders if order["status"] == order_status]
        return self._paginate(orders, page, size)

    def admin_list_orders(self, order_status: int | None = None, page: int = 1, size: int = 10) -> dict:
        orders = list(self.orders.values())
        if order_status is not None:
            orders = [order for order in orders if order["status"] == order_status]
        return self._paginate(orders, page, size)

    def get_order(self, uid: str, oid: str) -> dict:
        return deepcopy(self._get_order(uid, oid))

    def admin_get_order(self, oid: str) -> dict:
        return deepcopy(self._get_order_any_user(oid))

    def pay_order(self, uid: str, oid: str) -> dict:
        order = self._get_order(uid, oid)
        if order["status"] != ORDER_UNPAID:
            raise HTTPException(status_code=409, detail="only unpaid orders can be paid")
        order["status"] = ORDER_PAID
        return deepcopy(order)

    def ship_order(self, uid: str, oid: str) -> dict:
        order = self._get_order(uid, oid)
        if order["status"] != ORDER_PAID:
            raise HTTPException(status_code=409, detail="only paid orders can be shipped")
        order["status"] = ORDER_SHIPPED
        return deepcopy(order)

    def admin_ship_order(self, admin_id: str, oid: str) -> dict:
        self._get_admin(admin_id)
        order = self._get_order_any_user(oid)
        if order["status"] != ORDER_PAID:
            raise HTTPException(status_code=409, detail="only paid orders can be shipped")
        order["status"] = ORDER_SHIPPED
        return deepcopy(order)

    def cancel_order(self, uid: str, oid: str) -> dict:
        order = self._get_order(uid, oid)
        return self._cancel_order(order)

    def admin_cancel_order(self, admin_id: str, oid: str) -> dict:
        self._get_admin(admin_id)
        order = self._get_order_any_user(oid)
        return self._cancel_order(order)

    def confirm_order(self, uid: str, oid: str) -> dict:
        order = self._get_order(uid, oid)
        if order["status"] != ORDER_SHIPPED:
            raise HTTPException(status_code=409, detail="only shipped orders can be confirmed")
        order["status"] = ORDER_COMPLETED
        return deepcopy(order)

    def _cancel_order(self, order: dict) -> dict:
        if order["status"] in {ORDER_SHIPPED, ORDER_COMPLETED}:
            raise HTTPException(status_code=409, detail="shipped or completed orders cannot be cancelled")
        order["status"] = ORDER_CANCELLED
        return deepcopy(order)

    def _get_admin(self, admin_id: str) -> dict:
        admin = self.admins.get(admin_id)
        if admin is None:
            raise HTTPException(status_code=404, detail="admin not found")
        return admin

    def _get_user(self, uid: str) -> dict:
        user = self.users.get(uid)
        if user is None:
            raise HTTPException(status_code=404, detail="user not found")
        return user

    def _get_category(self, cid: str) -> dict:
        category = next((item for item in self.categories if item["cid"] == cid), None)
        if category is None:
            raise HTTPException(status_code=404, detail="category not found")
        return category

    def _get_book(self, bid: str) -> dict:
        book = next((item for item in self.books if item["bid"] == bid), None)
        if book is None:
            raise HTTPException(status_code=404, detail="book not found")
        return book

    def _get_cart_item(self, uid: str, cart_item_id: str) -> dict:
        item = self.cart_items.get(cart_item_id)
        if item is None or item["uid"] != uid:
            raise HTTPException(status_code=404, detail="cart item not found")
        return item

    def _get_order(self, uid: str, oid: str) -> dict:
        order = self.orders.get(oid)
        if order is None or order["uid"] != uid:
            raise HTTPException(status_code=404, detail="order not found")
        return order

    def _get_order_any_user(self, oid: str) -> dict:
        order = self.orders.get(oid)
        if order is None:
            raise HTTPException(status_code=404, detail="order not found")
        return order

    @staticmethod
    def _paginate(items: list[dict], page: int, size: int) -> dict:
        total = len(items)
        start = (page - 1) * size
        return {"page": page, "size": size, "total": total, "pages": ceil(total / size) if total else 0, "items": deepcopy(items[start:start + size])}

    @staticmethod
    def _new_id() -> str:
        return uuid4().hex

    @staticmethod
    def _public_user(user: dict, include_activation: bool = False) -> dict:
        data = {"uid": user["uid"], "loginname": user["loginname"], "email": user["email"], "status": user["status"]}
        if include_activation:
            data["activationCode"] = user["activationCode"]
        return data

    @staticmethod
    def _public_admin(admin: dict) -> dict:
        return {"adminId": admin["adminId"], "adminname": admin["adminname"]}

    @staticmethod
    def _cart_item_response(item: dict) -> dict:
        book = item["book"]
        return {"cartItemId": item["cartItemId"], "quantity": item["quantity"], "bid": item["bid"], "uid": item["uid"], "book": deepcopy(book), "subtotal": round(item["quantity"] * book["currPrice"], 2)}


store = BookstoreStore()
