from __future__ import annotations

from datetime import datetime, timedelta
from decimal import Decimal
import json
from math import ceil
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.auth import create_access_token, hash_password, password_needs_rehash, verify_password
from app.database import SessionLocal
from app.email_sender import send_verification_code
from app.models import (
    Admin,
    AIRecommendationCache,
    Book,
    BookChapter,
    CartItem,
    Category,
    EmailVerificationCode,
    Order,
    OrderItem,
    ReadingFavorite,
    ReadingBookmark,
    ReadingHighlight,
    ReadingHistory,
    ReadingNote,
    ReadingPreference,
    ReadingProgress,
    User,
)


ORDER_UNPAID = 1
ORDER_PAID = 2
ORDER_SHIPPED = 3
ORDER_COMPLETED = 4
ORDER_CANCELLED = 5
ORDER_REFUNDED = 6
EMAIL_CODE_EXPIRES_MINUTES = 10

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
    "contentSource",
    "copyrightStatus",
    "licenseName",
    "licenseUrl",
    "sourceUrl",
    "canReadFullText",
    "orderBy",
}

BOOK_DEFAULTS = {
    "contentSource": "manual",
    "copyrightStatus": "test_only",
    "licenseName": "",
    "licenseUrl": "",
    "sourceUrl": "",
    "canReadFullText": False,
}


class DatabaseBookstoreStore:
    def send_email_code(self, email: str, purpose: str) -> dict:
        normalized_email = self._normalize_email(email)
        with self._session() as db:
            if purpose == "register" and db.query(User).filter_by(email=normalized_email).first() is not None:
                raise HTTPException(status_code=409, detail="email already exists")
            if purpose == "login":
                user = db.query(User).filter_by(email=normalized_email).first()
                if user is None or not user.status:
                    raise HTTPException(status_code=404, detail="active user email not found")
            code = self._new_email_code()
            now = datetime.now()
            verification = EmailVerificationCode(
                codeId=self._new_id(),
                email=normalized_email,
                codeHash=hash_password(code),
                purpose=purpose,
                expiresAt=(now + timedelta(minutes=EMAIL_CODE_EXPIRES_MINUTES)).strftime("%Y-%m-%d %H:%M:%S"),
                used=False,
                createdAt=now.strftime("%Y-%m-%d %H:%M:%S"),
            )
            db.add(verification)
            db.commit()
            sent = send_verification_code(normalized_email, code, purpose)
            response = {"email": normalized_email, "purpose": purpose, "message": "verification code sent"}
            if not sent:
                response["devCode"] = code
            return response

    def register_with_email_code(self, email: str, code: str, loginname: str, loginpass: str) -> dict:
        normalized_email = self._normalize_email(email)
        with self._session() as db:
            if db.query(User).filter_by(loginname=loginname).first() is not None:
                raise HTTPException(status_code=409, detail="loginname already exists")
            if db.query(User).filter_by(email=normalized_email).first() is not None:
                raise HTTPException(status_code=409, detail="email already exists")
            self._consume_email_code(db, normalized_email, "register", code)
            user = User(
                uid=self._new_id(),
                loginname=loginname,
                loginpass=hash_password(loginpass),
                email=normalized_email,
                status=True,
                activationCode=self._new_id() + self._new_id(),
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            return self._auth_user_dict(user)

    def register(self, loginname: str, loginpass: str, email: str) -> dict:
        with self._session() as db:
            if db.query(User).filter_by(loginname=loginname).first() is not None:
                raise HTTPException(status_code=409, detail="loginname already exists")
            user = User(
                uid=self._new_id(),
                loginname=loginname,
                loginpass=hash_password(loginpass),
                email=email,
                status=False,
                activationCode=self._new_id() + self._new_id(),
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            return self._user_dict(user, include_activation=True)

    def activate(self, activation_code: str) -> dict:
        with self._session() as db:
            user = db.query(User).filter_by(activationCode=activation_code).first()
            if user is None:
                raise HTTPException(status_code=404, detail="activation code not found")
            user.status = True
            db.commit()
            db.refresh(user)
            return self._user_dict(user)

    def login(self, loginname: str, loginpass: str) -> dict:
        account = self._normalize_email(loginname) if "@" in loginname else loginname
        with self._session() as db:
            user = db.query(User).filter((User.loginname == account) | (User.email == account)).first()
            if user is None or not verify_password(loginpass, user.loginpass):
                raise HTTPException(status_code=401, detail="invalid credentials")
            if not user.status:
                raise HTTPException(status_code=403, detail="user is not activated")
            if password_needs_rehash(user.loginpass):
                user.loginpass = hash_password(loginpass)
                db.commit()
                db.refresh(user)
            return self._auth_user_dict(user)

    def login_with_email_code(self, email: str, code: str) -> dict:
        normalized_email = self._normalize_email(email)
        with self._session() as db:
            user = db.query(User).filter_by(email=normalized_email).first()
            if user is None or not user.status:
                raise HTTPException(status_code=404, detail="active user email not found")
            self._consume_email_code(db, normalized_email, "login", code)
            db.commit()
            db.refresh(user)
            return self._auth_user_dict(user)

    def change_password(self, uid: str, old_password: str, new_password: str) -> dict:
        with self._session() as db:
            user = self._get_user(db, uid)
            if not verify_password(old_password, user.loginpass):
                raise HTTPException(status_code=401, detail="old password is incorrect")
            user.loginpass = hash_password(new_password)
            db.commit()
            db.refresh(user)
            return self._user_dict(user)

    def logout(self, uid: str) -> dict:
        with self._session() as db:
            self._get_user(db, uid)
            return {"message": "logged out"}

    def admin_login(self, adminname: str, adminpwd: str) -> dict:
        with self._session() as db:
            admin = db.query(Admin).filter_by(adminname=adminname).first()
            if admin is None or admin.adminpwd != adminpwd:
                raise HTTPException(status_code=401, detail="invalid admin credentials")
            return self._admin_dict(admin)

    def admin_logout(self, admin_id: str) -> dict:
        with self._session() as db:
            self._get_admin(db, admin_id)
            return {"message": "admin logged out"}

    def list_categories(self) -> list[dict]:
        with self._session() as db:
            categories = db.query(Category).order_by(Category.orderBy).all()
            return [self._category_dict(category) for category in categories]

    def admin_add_category(self, admin_id: str, cname: str, desc: str, order_by: int, pid: str | None = None) -> dict:
        with self._session() as db:
            self._get_admin(db, admin_id)
            if pid is not None:
                self._get_category(db, pid)
            category = Category(cid=self._new_id(), cname=cname, pid=pid, desc=desc, orderBy=order_by)
            db.add(category)
            db.commit()
            db.refresh(category)
            return self._category_dict(category)

    def admin_update_category(self, admin_id: str, cid: str, updates: dict) -> dict:
        with self._session() as db:
            self._get_admin(db, admin_id)
            category = self._get_category(db, cid)
            for key in ("cname", "desc", "orderBy"):
                if updates.get(key) is not None:
                    setattr(category, key, updates[key])
            db.commit()
            db.refresh(category)
            return self._category_dict(category)

    def admin_delete_category(self, admin_id: str, cid: str) -> None:
        with self._session() as db:
            self._get_admin(db, admin_id)
            category = self._get_category(db, cid)
            if db.query(Category).filter_by(pid=cid).first() is not None:
                raise HTTPException(status_code=409, detail="category has child categories")
            if db.query(Book).filter_by(cid=cid).first() is not None:
                raise HTTPException(status_code=409, detail="category has books")
            db.delete(category)
            db.commit()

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
        with self._session() as db:
            query = db.query(Book)
            if category_id:
                query = query.filter(Book.cid == category_id)
            if name:
                query = query.filter(Book.bname.ilike(f"%{name}%"))
            if author:
                query = query.filter(Book.author.ilike(f"%{author}%"))
            if min_price is not None:
                query = query.filter(Book.currPrice >= min_price)
            if max_price is not None:
                query = query.filter(Book.currPrice <= max_price)
            total = query.count()
            books = query.order_by(Book.orderBy).offset((page - 1) * size).limit(size).all()
            return self._page([self._book_dict(book) for book in books], total, page, size)

    def get_book(self, bid: str) -> dict:
        with self._session() as db:
            return self._book_dict(self._get_book(db, bid))

    def get_book_preview(self, bid: str) -> dict:
        with self._session() as db:
            book = self._get_book(db, bid)
            data = self._book_dict(book)
            data["previewContent"] = book.previewContent
            return data

    def list_book_chapters(self, bid: str) -> dict:
        with self._session() as db:
            book = self._get_book(db, bid)
            chapters = db.query(BookChapter).filter_by(bid=bid).order_by(BookChapter.orderBy).all()
            return {
                "bid": bid,
                "bname": book.bname,
                "canReadFullText": bool(book.canReadFullText),
                "copyrightStatus": book.copyrightStatus,
                "items": [self._chapter_dict(chapter, include_content=False, book=book) for chapter in chapters],
            }

    def get_book_chapter(self, bid: str, chapter_id: str) -> dict:
        with self._session() as db:
            book = self._get_book(db, bid)
            chapter = db.get(BookChapter, chapter_id)
            if chapter is None or chapter.bid != bid:
                raise HTTPException(status_code=404, detail="chapter not found")
            if not book.canReadFullText:
                raise HTTPException(status_code=403, detail="full text is not available for this book")
            return self._chapter_dict(chapter, include_content=True, book=book)

    def admin_add_book(self, admin_id: str, data: dict) -> dict:
        with self._session() as db:
            self._get_admin(db, admin_id)
            self._get_category(db, data["cid"])
            book = Book(bid=self._new_id(), **{key: data.get(key, BOOK_DEFAULTS.get(key)) for key in BOOK_FIELDS})
            db.add(book)
            db.commit()
            db.refresh(book)
            return self._book_dict(book)

    def admin_update_book(self, admin_id: str, bid: str, updates: dict) -> dict:
        with self._session() as db:
            self._get_admin(db, admin_id)
            book = self._get_book(db, bid)
            if updates.get("cid") is not None:
                self._get_category(db, updates["cid"])
            for key in BOOK_FIELDS:
                if updates.get(key) is not None:
                    setattr(book, key, updates[key])
            db.commit()
            db.refresh(book)
            return self._book_dict(book)

    def admin_delete_book(self, admin_id: str, bid: str) -> None:
        with self._session() as db:
            self._get_admin(db, admin_id)
            book = self._get_book(db, bid)
            if db.query(OrderItem).filter_by(bid=bid).first() is not None:
                raise HTTPException(status_code=409, detail="book appears in an order")
            db.delete(book)
            db.commit()

    def admin_list_book_chapters(self, bid: str) -> dict:
        with self._session() as db:
            book = self._get_book(db, bid)
            chapters = db.query(BookChapter).filter_by(bid=bid).order_by(BookChapter.orderBy).all()
            return {
                "bid": bid,
                "bname": book.bname,
                "items": [self._chapter_dict(chapter, include_content=True, book=book) for chapter in chapters],
            }

    def admin_get_book_chapter(self, bid: str, chapter_id: str) -> dict:
        with self._session() as db:
            book = self._get_book(db, bid)
            chapter = self._get_book_chapter(db, bid, chapter_id)
            return self._chapter_dict(chapter, include_content=True, book=book)

    def admin_add_book_chapter(self, admin_id: str, bid: str, data: dict) -> dict:
        with self._session() as db:
            self._get_admin(db, admin_id)
            book = self._get_book(db, bid)
            content = data["content"]
            chapter = BookChapter(
                chapterId=self._new_id(),
                bid=bid,
                title=data["title"],
                content=content,
                wordCount=len(content),
                sourceUrl=data.get("sourceUrl") or "",
                orderBy=data.get("orderBy", 0),
            )
            db.add(chapter)
            db.commit()
            db.refresh(chapter)
            return self._chapter_dict(chapter, include_content=True, book=book)

    def admin_update_book_chapter(self, admin_id: str, bid: str, chapter_id: str, updates: dict) -> dict:
        with self._session() as db:
            self._get_admin(db, admin_id)
            book = self._get_book(db, bid)
            chapter = self._get_book_chapter(db, bid, chapter_id)
            for key in ("title", "sourceUrl", "orderBy"):
                if updates.get(key) is not None:
                    setattr(chapter, key, updates[key])
            if updates.get("content") is not None:
                chapter.content = updates["content"]
                chapter.wordCount = len(updates["content"])
            db.commit()
            db.refresh(chapter)
            return self._chapter_dict(chapter, include_content=True, book=book)

    def admin_delete_book_chapter(self, admin_id: str, bid: str, chapter_id: str) -> None:
        with self._session() as db:
            self._get_admin(db, admin_id)
            chapter = self._get_book_chapter(db, bid, chapter_id)
            db.delete(chapter)
            db.commit()

    def add_cart_item(self, uid: str, bid: str, quantity: int) -> dict:
        with self._session() as db:
            self._get_user(db, uid)
            book = self._get_book(db, bid)
            item = db.query(CartItem).filter_by(uid=uid, bid=bid).first()
            if item is None:
                item = CartItem(cartItemId=self._new_id(), quantity=quantity, bid=bid, uid=uid, orderBy=db.query(CartItem).count() + 1)
                db.add(item)
            else:
                item.quantity += quantity
            db.commit()
            db.refresh(item)
            item.book = book
            return self._cart_item_dict(item)

    def get_cart(self, uid: str) -> dict:
        with self._session() as db:
            self._get_user(db, uid)
            items = db.query(CartItem).filter_by(uid=uid).order_by(CartItem.orderBy).all()
            item_dicts = [self._cart_item_dict(item) for item in items]
            return {
                "uid": uid,
                "items": item_dicts,
                "totalQuantity": sum(item["quantity"] for item in item_dicts),
                "total": round(sum(item["subtotal"] for item in item_dicts), 2),
            }

    def update_cart_item(self, uid: str, cart_item_id: str, quantity: int) -> dict:
        with self._session() as db:
            item = self._get_cart_item(db, uid, cart_item_id)
            item.quantity = quantity
            db.commit()
            db.refresh(item)
            return self._cart_item_dict(item)

    def delete_cart_item(self, uid: str, cart_item_id: str) -> None:
        with self._session() as db:
            item = self._get_cart_item(db, uid, cart_item_id)
            db.delete(item)
            db.commit()

    def delete_cart_items(self, uid: str, cart_item_ids: list[str]) -> None:
        with self._session() as db:
            items = [self._get_cart_item(db, uid, cart_item_id) for cart_item_id in cart_item_ids]
            for item in items:
                db.delete(item)
            db.commit()

    def create_order(self, uid: str, cart_item_ids: list[str], address: str) -> dict:
        with self._session() as db:
            self._get_user(db, uid)
            cart_items = [self._get_cart_item(db, uid, cart_item_id) for cart_item_id in cart_item_ids]
            oid = self._new_id()
            order_items = []
            for item in cart_items:
                order_items.append(
                    OrderItem(
                        orderItemId=self._new_id(),
                        quantity=item.quantity,
                        subtotal=self._money(item.quantity * item.book.currPrice),
                        bid=item.bid,
                        bname=item.book.bname,
                        currPrice=item.book.currPrice,
                        image_b=item.book.image_b,
                        oid=oid,
                    )
                )
            order = Order(
                oid=oid,
                ordertime=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                total=self._money(sum(item.subtotal for item in order_items)),
                status=ORDER_UNPAID,
                address=address,
                uid=uid,
            )
            db.add(order)
            db.add_all(order_items)
            for item in cart_items:
                db.delete(item)
            db.commit()
            db.refresh(order)
            return self._order_dict(order)

    def list_orders(self, uid: str, order_status: int | None = None, page: int = 1, size: int = 10) -> dict:
        with self._session() as db:
            self._get_user(db, uid)
            query = db.query(Order).filter_by(uid=uid)
            if order_status is not None:
                query = query.filter(Order.status == order_status)
            total = query.count()
            orders = query.order_by(Order.ordertime.desc()).offset((page - 1) * size).limit(size).all()
            return self._page([self._order_dict(order) for order in orders], total, page, size)

    def admin_list_orders(self, order_status: int | None = None, page: int = 1, size: int = 10) -> dict:
        with self._session() as db:
            query = db.query(Order)
            if order_status is not None:
                query = query.filter(Order.status == order_status)
            total = query.count()
            orders = query.order_by(Order.ordertime.desc()).offset((page - 1) * size).limit(size).all()
            return self._page([self._order_dict(order) for order in orders], total, page, size)

    def get_order(self, uid: str, oid: str) -> dict:
        with self._session() as db:
            return self._order_dict(self._get_order(db, uid, oid))

    def admin_get_order(self, oid: str) -> dict:
        with self._session() as db:
            return self._order_dict(self._get_order_any_user(db, oid))

    def require_admin(self, admin_id: str) -> None:
        with self._session() as db:
            self._get_admin(db, admin_id)

    def pay_order(self, uid: str, oid: str) -> dict:
        with self._session() as db:
            order = self._get_order(db, uid, oid)
            if order.status != ORDER_UNPAID:
                raise HTTPException(status_code=409, detail="only unpaid orders can be paid")
            order.status = ORDER_PAID
            db.commit()
            db.refresh(order)
            return self._order_dict(order)

    def ship_order(self, uid: str, oid: str) -> dict:
        with self._session() as db:
            order = self._get_order(db, uid, oid)
            return self._ship_order(db, order)

    def admin_ship_order(self, admin_id: str, oid: str) -> dict:
        with self._session() as db:
            self._get_admin(db, admin_id)
            order = self._get_order_any_user(db, oid)
            return self._ship_order(db, order)

    def cancel_order(self, uid: str, oid: str) -> dict:
        with self._session() as db:
            order = self._get_order(db, uid, oid)
            return self._cancel_order(db, order)

    def admin_cancel_order(self, admin_id: str, oid: str) -> dict:
        with self._session() as db:
            self._get_admin(db, admin_id)
            order = self._get_order_any_user(db, oid)
            return self._cancel_order(db, order)

    def admin_refund_order(self, admin_id: str, oid: str) -> dict:
        with self._session() as db:
            self._get_admin(db, admin_id)
            order = self._get_order_any_user(db, oid)
            if order.status != ORDER_PAID:
                raise HTTPException(status_code=409, detail="only paid orders can be refunded")
            order.status = ORDER_REFUNDED
            db.commit()
            db.refresh(order)
            return self._order_dict(order)

    def confirm_order(self, uid: str, oid: str) -> dict:
        with self._session() as db:
            order = self._get_order(db, uid, oid)
            if order.status != ORDER_SHIPPED:
                raise HTTPException(status_code=409, detail="only shipped orders can be confirmed")
            order.status = ORDER_COMPLETED
            db.commit()
            db.refresh(order)
            return self._order_dict(order)

    def get_reading_preferences(self, uid: str) -> dict:
        with self._session() as db:
            self._get_user(db, uid)
            preference = db.get(ReadingPreference, uid)
            if preference is None:
                return {"uid": uid, "topics": [], "moods": [], "goal": ""}
            return self._preference_dict(preference)

    def save_reading_preferences(self, uid: str, topics: list[str], moods: list[str], goal: str) -> dict:
        with self._session() as db:
            self._get_user(db, uid)
            preference = db.get(ReadingPreference, uid)
            if preference is None:
                preference = ReadingPreference(uid=uid)
                db.add(preference)
            preference.topics = self._join_list(topics)
            preference.moods = self._join_list(moods)
            preference.goal = goal
            db.commit()
            db.refresh(preference)
            return self._preference_dict(preference)

    def list_reading_favorites(self, uid: str) -> dict:
        with self._session() as db:
            self._get_user(db, uid)
            favorites = db.query(ReadingFavorite).filter_by(uid=uid).order_by(ReadingFavorite.createdAt.desc()).all()
            return {"uid": uid, "items": [self._favorite_dict(favorite) for favorite in favorites]}

    def add_reading_favorite(self, uid: str, bid: str) -> dict:
        with self._session() as db:
            self._get_user(db, uid)
            self._get_book(db, bid)
            favorite = db.query(ReadingFavorite).filter_by(uid=uid, bid=bid).first()
            if favorite is None:
                favorite = ReadingFavorite(favoriteId=self._new_id(), uid=uid, bid=bid, createdAt=self._now())
                db.add(favorite)
                db.commit()
                db.refresh(favorite)
            return self._favorite_dict(favorite)

    def delete_reading_favorite(self, uid: str, bid: str) -> None:
        with self._session() as db:
            self._get_user(db, uid)
            favorite = db.query(ReadingFavorite).filter_by(uid=uid, bid=bid).first()
            if favorite is not None:
                db.delete(favorite)
                db.commit()

    def list_reading_history(self, uid: str) -> dict:
        with self._session() as db:
            self._get_user(db, uid)
            history = db.query(ReadingHistory).filter_by(uid=uid).order_by(ReadingHistory.createdAt.desc()).limit(20).all()
            return {"uid": uid, "items": [self._history_dict(item) for item in history]}

    def add_reading_history(self, uid: str, bid: str, action: str, progress_percent: int) -> dict:
        with self._session() as db:
            self._get_user(db, uid)
            self._get_book(db, bid)
            item = ReadingHistory(
                historyId=self._new_id(),
                uid=uid,
                bid=bid,
                action=action,
                progressPercent=progress_percent,
                createdAt=self._now(),
            )
            db.add(item)
            db.commit()
            db.refresh(item)
            return self._history_dict(item)

    def list_reading_progress(self, uid: str) -> dict:
        with self._session() as db:
            self._get_user(db, uid)
            progress = db.query(ReadingProgress).filter_by(uid=uid).order_by(ReadingProgress.updatedAt.desc()).all()
            return {"uid": uid, "items": [self._progress_dict(item) for item in progress]}

    def save_reading_progress(self, uid: str, bid: str, progress_percent: int, chapter_id: str | None = None, paragraph_index: int = 0) -> dict:
        with self._session() as db:
            self._get_user(db, uid)
            self._get_book(db, bid)
            if chapter_id is not None:
                self._get_book_chapter(db, bid, chapter_id)
            item = db.query(ReadingProgress).filter_by(uid=uid, bid=bid).first()
            if item is None:
                item = ReadingProgress(progressId=self._new_id(), uid=uid, bid=bid)
                db.add(item)
            item.chapterId = chapter_id
            item.paragraphIndex = paragraph_index
            item.progressPercent = progress_percent
            item.updatedAt = self._now()
            db.commit()
            db.refresh(item)
            return self._progress_dict(item)

    def list_reading_bookmarks(self, uid: str, bid: str | None = None) -> dict:
        with self._session() as db:
            self._get_user(db, uid)
            query = db.query(ReadingBookmark).filter_by(uid=uid)
            if bid is not None:
                query = query.filter_by(bid=bid)
            items = query.order_by(ReadingBookmark.createdAt.desc()).all()
            return {"uid": uid, "items": [self._bookmark_dict(item) for item in items]}

    def add_reading_bookmark(self, uid: str, bid: str, chapter_id: str, paragraph_index: int, note: str) -> dict:
        with self._session() as db:
            self._get_user(db, uid)
            self._get_book(db, bid)
            self._get_book_chapter(db, bid, chapter_id)
            item = ReadingBookmark(
                bookmarkId=self._new_id(),
                uid=uid,
                bid=bid,
                chapterId=chapter_id,
                paragraphIndex=paragraph_index,
                note=note,
                createdAt=self._now(),
            )
            db.add(item)
            db.commit()
            db.refresh(item)
            return self._bookmark_dict(item)

    def delete_reading_bookmark(self, uid: str, bookmark_id: str) -> None:
        with self._session() as db:
            item = self._get_reader_item(db, ReadingBookmark, "bookmarkId", bookmark_id, uid, "bookmark not found")
            db.delete(item)
            db.commit()

    def list_reading_notes(self, uid: str, bid: str | None = None) -> dict:
        with self._session() as db:
            self._get_user(db, uid)
            query = db.query(ReadingNote).filter_by(uid=uid)
            if bid is not None:
                query = query.filter_by(bid=bid)
            items = query.order_by(ReadingNote.updatedAt.desc()).all()
            return {"uid": uid, "items": [self._note_dict(item) for item in items]}

    def add_reading_note(self, uid: str, bid: str, chapter_id: str, paragraph_index: int, selected_text: str, note: str) -> dict:
        with self._session() as db:
            self._get_user(db, uid)
            self._get_book(db, bid)
            self._get_book_chapter(db, bid, chapter_id)
            now = self._now()
            item = ReadingNote(
                noteId=self._new_id(),
                uid=uid,
                bid=bid,
                chapterId=chapter_id,
                paragraphIndex=paragraph_index,
                selectedText=selected_text,
                note=note,
                createdAt=now,
                updatedAt=now,
            )
            db.add(item)
            db.commit()
            db.refresh(item)
            return self._note_dict(item)

    def update_reading_note(self, uid: str, note_id: str, note: str) -> dict:
        with self._session() as db:
            item = self._get_reader_item(db, ReadingNote, "noteId", note_id, uid, "note not found")
            item.note = note
            item.updatedAt = self._now()
            db.commit()
            db.refresh(item)
            return self._note_dict(item)

    def delete_reading_note(self, uid: str, note_id: str) -> None:
        with self._session() as db:
            item = self._get_reader_item(db, ReadingNote, "noteId", note_id, uid, "note not found")
            db.delete(item)
            db.commit()

    def list_reading_highlights(self, uid: str, bid: str | None = None) -> dict:
        with self._session() as db:
            self._get_user(db, uid)
            query = db.query(ReadingHighlight).filter_by(uid=uid)
            if bid is not None:
                query = query.filter_by(bid=bid)
            items = query.order_by(ReadingHighlight.createdAt.desc()).all()
            return {"uid": uid, "items": [self._highlight_dict(item) for item in items]}

    def add_reading_highlight(self, uid: str, bid: str, chapter_id: str, paragraph_index: int, selected_text: str, color: str) -> dict:
        with self._session() as db:
            self._get_user(db, uid)
            self._get_book(db, bid)
            self._get_book_chapter(db, bid, chapter_id)
            item = ReadingHighlight(
                highlightId=self._new_id(),
                uid=uid,
                bid=bid,
                chapterId=chapter_id,
                paragraphIndex=paragraph_index,
                selectedText=selected_text,
                color=color,
                createdAt=self._now(),
            )
            db.add(item)
            db.commit()
            db.refresh(item)
            return self._highlight_dict(item)

    def delete_reading_highlight(self, uid: str, highlight_id: str) -> None:
        with self._session() as db:
            item = self._get_reader_item(db, ReadingHighlight, "highlightId", highlight_id, uid, "highlight not found")
            db.delete(item)
            db.commit()

    def get_personalized_profile(self, uid: str, query: str | None = None) -> dict:
        with self._session() as db:
            self._get_user(db, uid)
            preference = db.get(ReadingPreference, uid)
            favorites = db.query(ReadingFavorite).filter_by(uid=uid).order_by(ReadingFavorite.createdAt.desc()).limit(10).all()
            history = db.query(ReadingHistory).filter_by(uid=uid).order_by(ReadingHistory.createdAt.desc()).limit(10).all()
            progress = db.query(ReadingProgress).filter_by(uid=uid).order_by(ReadingProgress.updatedAt.desc()).limit(10).all()
            books = db.query(Book).order_by(Book.orderBy).limit(20).all()
            return {
                "uid": uid,
                "query": query or "",
                "preferences": self._preference_dict(preference) if preference is not None else {"uid": uid, "topics": [], "moods": [], "goal": ""},
                "favorites": [self._favorite_dict(favorite) for favorite in favorites],
                "history": [self._history_dict(item) for item in history],
                "progress": [self._progress_dict(item) for item in progress],
                "availableBooks": [self._book_dict(book) for book in books],
            }

    def get_ai_recommendation_cache(self, uid: str, cache_key: str) -> dict | None:
        with self._session() as db:
            item = db.query(AIRecommendationCache).filter_by(uid=uid, cacheKey=cache_key).first()
            if item is None:
                return None
            try:
                result = json.loads(item.resultJson)
            except json.JSONDecodeError:
                return None
            if not isinstance(result, dict):
                return None
            result["cache"] = {"hit": True, "profileHash": item.profileHash}
            return result

    def save_ai_recommendation_cache(self, uid: str, cache_key: str, profile_hash: str, query: str, result: dict) -> None:
        with self._session() as db:
            self._get_user(db, uid)
            result_json = json.dumps(result, ensure_ascii=False)
            item = db.query(AIRecommendationCache).filter_by(cacheKey=cache_key).first()
            if item is None:
                item = AIRecommendationCache(
                    cacheId=self._new_id(),
                    uid=uid,
                    cacheKey=cache_key,
                    profileHash=profile_hash,
                    query=query,
                    resultJson=result_json,
                    createdAt=self._now(),
                )
                db.add(item)
            else:
                item.uid = uid
                item.profileHash = profile_hash
                item.query = query
                item.resultJson = result_json
                item.createdAt = self._now()
            db.commit()

    def _ship_order(self, db: Session, order: Order) -> dict:
        if order.status != ORDER_PAID:
            raise HTTPException(status_code=409, detail="only paid orders can be shipped")
        order.status = ORDER_SHIPPED
        db.commit()
        db.refresh(order)
        return self._order_dict(order)

    def _cancel_order(self, db: Session, order: Order) -> dict:
        if order.status in {ORDER_SHIPPED, ORDER_COMPLETED}:
            raise HTTPException(status_code=409, detail="shipped or completed orders cannot be cancelled")
        order.status = ORDER_CANCELLED
        db.commit()
        db.refresh(order)
        return self._order_dict(order)

    @staticmethod
    def _session():
        return SessionLocal()

    @staticmethod
    def _new_id() -> str:
        return uuid4().hex

    @staticmethod
    def _new_email_code() -> str:
        return f"{uuid4().int % 1000000:06d}"

    @staticmethod
    def _now() -> str:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @staticmethod
    def _join_list(values: list[str]) -> str:
        return ",".join(value.strip() for value in values if value.strip())

    @staticmethod
    def _split_list(value: str | None) -> list[str]:
        if not value:
            return []
        return [item for item in value.split(",") if item]

    @staticmethod
    def _normalize_email(email: str) -> str:
        return email.strip().lower()

    @classmethod
    def _consume_email_code(cls, db: Session, email: str, purpose: str, code: str) -> None:
        verification = (
            db.query(EmailVerificationCode)
            .filter_by(email=email, purpose=purpose, used=False)
            .order_by(EmailVerificationCode.createdAt.desc())
            .first()
        )
        if verification is None:
            raise HTTPException(status_code=401, detail="invalid verification code")
        expires_at = datetime.strptime(verification.expiresAt, "%Y-%m-%d %H:%M:%S")
        if expires_at < datetime.now() or not verify_password(code, verification.codeHash):
            raise HTTPException(status_code=401, detail="invalid verification code")
        verification.used = True

    @staticmethod
    def _money(value) -> Decimal:
        return Decimal(value).quantize(Decimal("0.01"))

    @staticmethod
    def _page(items: list[dict], total: int, page: int, size: int) -> dict:
        return {"page": page, "size": size, "total": total, "pages": ceil(total / size) if total else 0, "items": items}

    @staticmethod
    def _get_user(db: Session, uid: str) -> User:
        user = db.get(User, uid)
        if user is None:
            raise HTTPException(status_code=404, detail="user not found")
        return user

    @staticmethod
    def _get_admin(db: Session, admin_id: str) -> Admin:
        admin = db.get(Admin, admin_id)
        if admin is None:
            raise HTTPException(status_code=404, detail="admin not found")
        return admin

    @staticmethod
    def _get_category(db: Session, cid: str) -> Category:
        category = db.get(Category, cid)
        if category is None:
            raise HTTPException(status_code=404, detail="category not found")
        return category

    @staticmethod
    def _get_book(db: Session, bid: str) -> Book:
        book = db.get(Book, bid)
        if book is None:
            raise HTTPException(status_code=404, detail="book not found")
        return book

    @staticmethod
    def _get_book_chapter(db: Session, bid: str, chapter_id: str) -> BookChapter:
        chapter = db.get(BookChapter, chapter_id)
        if chapter is None or chapter.bid != bid:
            raise HTTPException(status_code=404, detail="chapter not found")
        return chapter

    @staticmethod
    def _get_reader_item(db: Session, model, id_field: str, item_id: str, uid: str, error_detail: str):
        item = db.query(model).filter(getattr(model, id_field) == item_id, model.uid == uid).first()
        if item is None:
            raise HTTPException(status_code=404, detail=error_detail)
        return item

    @staticmethod
    def _get_cart_item(db: Session, uid: str, cart_item_id: str) -> CartItem:
        item = db.get(CartItem, cart_item_id)
        if item is None or item.uid != uid:
            raise HTTPException(status_code=404, detail="cart item not found")
        return item

    @staticmethod
    def _get_order(db: Session, uid: str, oid: str) -> Order:
        order = db.get(Order, oid)
        if order is None or order.uid != uid:
            raise HTTPException(status_code=404, detail="order not found")
        return order

    @staticmethod
    def _get_order_any_user(db: Session, oid: str) -> Order:
        order = db.get(Order, oid)
        if order is None:
            raise HTTPException(status_code=404, detail="order not found")
        return order

    @staticmethod
    def _user_dict(user: User, include_activation: bool = False) -> dict:
        data = {"uid": user.uid, "loginname": user.loginname, "email": user.email, "status": bool(user.status)}
        if include_activation:
            data["activationCode"] = user.activationCode
        return data

    @classmethod
    def _auth_user_dict(cls, user: User) -> dict:
        data = cls._user_dict(user)
        data["accessToken"] = create_access_token(user.uid, user.loginname)
        data["tokenType"] = "bearer"
        return data

    @staticmethod
    def _admin_dict(admin: Admin) -> dict:
        return {"adminId": admin.adminId, "adminname": admin.adminname}

    @staticmethod
    def _category_dict(category: Category) -> dict:
        return {"cid": category.cid, "cname": category.cname, "pid": category.pid, "desc": category.desc, "orderBy": category.orderBy}

    @classmethod
    def _book_dict(cls, book: Book) -> dict:
        return {
            "bid": book.bid,
            "bname": book.bname,
            "author": book.author,
            "price": float(book.price),
            "currPrice": float(book.currPrice),
            "discount": float(book.discount),
            "press": book.press,
            "edition": book.edition,
            "pageNum": book.pageNum,
            "wordNum": book.wordNum,
            "printtime": book.printtime,
            "booksize": book.booksize,
            "paper": book.paper,
            "cid": book.cid,
            "image_w": book.image_w,
            "image_b": book.image_b,
            "isFree": bool(book.isFree),
            "previewTitle": book.previewTitle,
            "contentSource": book.contentSource,
            "copyrightStatus": book.copyrightStatus,
            "licenseName": book.licenseName,
            "licenseUrl": book.licenseUrl,
            "sourceUrl": book.sourceUrl,
            "canReadFullText": bool(book.canReadFullText),
            "orderBy": book.orderBy,
        }

    @staticmethod
    def _chapter_dict(chapter: BookChapter, include_content: bool, book: Book) -> dict:
        data = {
            "chapterId": chapter.chapterId,
            "bid": chapter.bid,
            "title": chapter.title,
            "wordCount": chapter.wordCount,
            "sourceUrl": chapter.sourceUrl,
            "orderBy": chapter.orderBy,
            "contentSource": book.contentSource,
            "copyrightStatus": book.copyrightStatus,
        }
        if include_content:
            data["content"] = chapter.content
        return data

    @classmethod
    def _preference_dict(cls, preference: ReadingPreference) -> dict:
        return {
            "uid": preference.uid,
            "topics": cls._split_list(preference.topics),
            "moods": cls._split_list(preference.moods),
            "goal": preference.goal,
        }

    @classmethod
    def _favorite_dict(cls, favorite: ReadingFavorite) -> dict:
        return {
            "favoriteId": favorite.favoriteId,
            "uid": favorite.uid,
            "bid": favorite.bid,
            "createdAt": favorite.createdAt,
            "book": cls._book_dict(favorite.book),
        }

    @classmethod
    def _history_dict(cls, item: ReadingHistory) -> dict:
        return {
            "historyId": item.historyId,
            "uid": item.uid,
            "bid": item.bid,
            "action": item.action,
            "progressPercent": item.progressPercent,
            "createdAt": item.createdAt,
            "book": cls._book_dict(item.book),
        }

    @classmethod
    def _progress_dict(cls, item: ReadingProgress) -> dict:
        return {
            "progressId": item.progressId,
            "uid": item.uid,
            "bid": item.bid,
            "chapterId": item.chapterId,
            "paragraphIndex": item.paragraphIndex,
            "progressPercent": item.progressPercent,
            "updatedAt": item.updatedAt,
            "book": cls._book_dict(item.book),
            "chapter": cls._chapter_position_dict(item.chapter) if item.chapter is not None else None,
        }

    @staticmethod
    def _chapter_position_dict(chapter: BookChapter) -> dict:
        return {
            "chapterId": chapter.chapterId,
            "bid": chapter.bid,
            "title": chapter.title,
            "orderBy": chapter.orderBy,
        }

    @classmethod
    def _bookmark_dict(cls, item: ReadingBookmark) -> dict:
        return {
            "bookmarkId": item.bookmarkId,
            "uid": item.uid,
            "bid": item.bid,
            "chapterId": item.chapterId,
            "paragraphIndex": item.paragraphIndex,
            "note": item.note,
            "createdAt": item.createdAt,
            "book": cls._book_dict(item.book),
            "chapter": cls._chapter_position_dict(item.chapter),
        }

    @classmethod
    def _note_dict(cls, item: ReadingNote) -> dict:
        return {
            "noteId": item.noteId,
            "uid": item.uid,
            "bid": item.bid,
            "chapterId": item.chapterId,
            "paragraphIndex": item.paragraphIndex,
            "selectedText": item.selectedText,
            "note": item.note,
            "createdAt": item.createdAt,
            "updatedAt": item.updatedAt,
            "book": cls._book_dict(item.book),
            "chapter": cls._chapter_position_dict(item.chapter),
        }

    @classmethod
    def _highlight_dict(cls, item: ReadingHighlight) -> dict:
        return {
            "highlightId": item.highlightId,
            "uid": item.uid,
            "bid": item.bid,
            "chapterId": item.chapterId,
            "paragraphIndex": item.paragraphIndex,
            "selectedText": item.selectedText,
            "color": item.color,
            "createdAt": item.createdAt,
            "book": cls._book_dict(item.book),
            "chapter": cls._chapter_position_dict(item.chapter),
        }

    @classmethod
    def _cart_item_dict(cls, item: CartItem) -> dict:
        book = item.book
        return {
            "cartItemId": item.cartItemId,
            "quantity": item.quantity,
            "bid": item.bid,
            "uid": item.uid,
            "book": cls._book_dict(book),
            "subtotal": round(item.quantity * float(book.currPrice), 2),
        }

    @classmethod
    def _order_dict(cls, order: Order) -> dict:
        return {
            "oid": order.oid,
            "ordertime": order.ordertime,
            "total": float(order.total),
            "status": order.status,
            "address": order.address,
            "uid": order.uid,
            "items": [cls._order_item_dict(item) for item in order.items],
        }

    @staticmethod
    def _order_item_dict(item: OrderItem) -> dict:
        return {
            "orderItemId": item.orderItemId,
            "quantity": item.quantity,
            "subtotal": float(item.subtotal),
            "bid": item.bid,
            "bname": item.bname,
            "currPrice": float(item.currPrice),
            "image_b": item.image_b,
            "oid": item.oid,
        }


store = DatabaseBookstoreStore()
