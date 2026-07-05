from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app.alipay_service import AlipayConfigError, AlipaySandboxService
from app.auth import get_current_user_payload, require_same_user
from app.schemas import (
    AIBookDetailRequest,
    AIRecommendationRequest,
    ActivateRequest,
    AdminActionRequest,
    AdminBookCreateRequest,
    AdminBookUpdateRequest,
    AdminCategoryCreateRequest,
    AdminCategoryUpdateRequest,
    AdminChapterCreateRequest,
    AdminChapterUpdateRequest,
    AdminChildCategoryCreateRequest,
    AdminLoginRequest,
    AdminRefundRequest,
    CartAddRequest,
    CartBatchDeleteRequest,
    CartUpdateRequest,
    ChangePasswordRequest,
    EmailCodeLoginRequest,
    EmailCodeRegisterRequest,
    EmailCodeSendRequest,
    LoginRequest,
    OrderCreateRequest,
    PersonalizedRecommendationRequest,
    ReadingBookRequest,
    ReadingBookmarkRequest,
    ReadingHighlightRequest,
    ReadingHistoryRequest,
    ReadingNoteRequest,
    ReadingNoteUpdateRequest,
    ReadingPreferencesRequest,
    ReadingProgressRequest,
    RegisterRequest,
    UserActionRequest,
)
from app.db_store import store
from app.llm import describe_book_with_ai, recommend_books_with_ai, recommend_personalized_books_with_ai


router = APIRouter()

@router.post("/ai/book-recommendations")
def recommend_books(payload: AIRecommendationRequest) -> dict:
    return recommend_books_with_ai(payload)


@router.post("/ai/book-detail")
def describe_book(payload: AIBookDetailRequest) -> dict:
    return describe_book_with_ai(payload)


@router.post("/ai/personalized-recommendations")
def personalized_recommendations(
    payload: PersonalizedRecommendationRequest,
    current_user: dict = Depends(get_current_user_payload),
) -> dict:
    uid = require_same_user(payload.uid, current_user)
    profile = store.get_personalized_profile(uid, payload.query)
    return recommend_personalized_books_with_ai(profile)


@router.get("/reading/preferences")
def get_reading_preferences(uid: str, current_user: dict = Depends(get_current_user_payload)) -> dict:
    require_same_user(uid, current_user)
    return store.get_reading_preferences(uid)


@router.put("/reading/preferences")
def save_reading_preferences(
    payload: ReadingPreferencesRequest,
    current_user: dict = Depends(get_current_user_payload),
) -> dict:
    uid = require_same_user(payload.uid, current_user)
    return store.save_reading_preferences(uid, payload.topics, payload.moods, payload.goal)


@router.get("/reading/favorites")
def list_reading_favorites(uid: str, current_user: dict = Depends(get_current_user_payload)) -> dict:
    require_same_user(uid, current_user)
    return store.list_reading_favorites(uid)


@router.post("/reading/favorites", status_code=status.HTTP_201_CREATED)
def add_reading_favorite(payload: ReadingBookRequest, current_user: dict = Depends(get_current_user_payload)) -> dict:
    uid = require_same_user(payload.uid, current_user)
    return store.add_reading_favorite(uid, payload.bid)


@router.delete("/reading/favorites/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_reading_favorite(book_id: str, uid: str, current_user: dict = Depends(get_current_user_payload)) -> Response:
    require_same_user(uid, current_user)
    store.delete_reading_favorite(uid, book_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/reading/history")
def list_reading_history(uid: str, current_user: dict = Depends(get_current_user_payload)) -> dict:
    require_same_user(uid, current_user)
    return store.list_reading_history(uid)


@router.post("/reading/history", status_code=status.HTTP_201_CREATED)
def add_reading_history(payload: ReadingHistoryRequest, current_user: dict = Depends(get_current_user_payload)) -> dict:
    uid = require_same_user(payload.uid, current_user)
    return store.add_reading_history(uid, payload.bid, payload.action, payload.progressPercent)


@router.get("/reading/progress")
def list_reading_progress(uid: str, current_user: dict = Depends(get_current_user_payload)) -> dict:
    require_same_user(uid, current_user)
    return store.list_reading_progress(uid)


@router.put("/reading/progress")
def save_reading_progress(payload: ReadingProgressRequest, current_user: dict = Depends(get_current_user_payload)) -> dict:
    uid = require_same_user(payload.uid, current_user)
    return store.save_reading_progress(uid, payload.bid, payload.progressPercent, payload.chapterId, payload.paragraphIndex)


@router.get("/reading/bookmarks")
def list_reading_bookmarks(
    uid: str,
    bid: str | None = None,
    current_user: dict = Depends(get_current_user_payload),
) -> dict:
    require_same_user(uid, current_user)
    return store.list_reading_bookmarks(uid, bid)


@router.post("/reading/bookmarks", status_code=status.HTTP_201_CREATED)
def add_reading_bookmark(payload: ReadingBookmarkRequest, current_user: dict = Depends(get_current_user_payload)) -> dict:
    uid = require_same_user(payload.uid, current_user)
    return store.add_reading_bookmark(uid, payload.bid, payload.chapterId, payload.paragraphIndex, payload.note)


@router.delete("/reading/bookmarks/{bookmark_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_reading_bookmark(bookmark_id: str, uid: str, current_user: dict = Depends(get_current_user_payload)) -> Response:
    require_same_user(uid, current_user)
    store.delete_reading_bookmark(uid, bookmark_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/reading/notes")
def list_reading_notes(
    uid: str,
    bid: str | None = None,
    current_user: dict = Depends(get_current_user_payload),
) -> dict:
    require_same_user(uid, current_user)
    return store.list_reading_notes(uid, bid)


@router.post("/reading/notes", status_code=status.HTTP_201_CREATED)
def add_reading_note(payload: ReadingNoteRequest, current_user: dict = Depends(get_current_user_payload)) -> dict:
    uid = require_same_user(payload.uid, current_user)
    return store.add_reading_note(uid, payload.bid, payload.chapterId, payload.paragraphIndex, payload.selectedText, payload.note)


@router.patch("/reading/notes/{note_id}")
def update_reading_note(note_id: str, payload: ReadingNoteUpdateRequest, current_user: dict = Depends(get_current_user_payload)) -> dict:
    uid = require_same_user(payload.uid, current_user)
    return store.update_reading_note(uid, note_id, payload.note)


@router.delete("/reading/notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_reading_note(note_id: str, uid: str, current_user: dict = Depends(get_current_user_payload)) -> Response:
    require_same_user(uid, current_user)
    store.delete_reading_note(uid, note_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/reading/highlights")
def list_reading_highlights(
    uid: str,
    bid: str | None = None,
    current_user: dict = Depends(get_current_user_payload),
) -> dict:
    require_same_user(uid, current_user)
    return store.list_reading_highlights(uid, bid)


@router.post("/reading/highlights", status_code=status.HTTP_201_CREATED)
def add_reading_highlight(payload: ReadingHighlightRequest, current_user: dict = Depends(get_current_user_payload)) -> dict:
    uid = require_same_user(payload.uid, current_user)
    return store.add_reading_highlight(uid, payload.bid, payload.chapterId, payload.paragraphIndex, payload.selectedText, payload.color)


@router.delete("/reading/highlights/{highlight_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_reading_highlight(highlight_id: str, uid: str, current_user: dict = Depends(get_current_user_payload)) -> Response:
    require_same_user(uid, current_user)
    store.delete_reading_highlight(uid, highlight_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/users/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest) -> dict:
    return store.register(payload.loginname, payload.loginpass, payload.email)


@router.post("/users/email-code/send")
def send_email_code(payload: EmailCodeSendRequest) -> dict:
    return store.send_email_code(payload.email, payload.purpose)


@router.post("/users/register-with-email-code", status_code=status.HTTP_201_CREATED)
def register_with_email_code(payload: EmailCodeRegisterRequest) -> dict:
    return store.register_with_email_code(payload.email, payload.code, payload.loginname, payload.loginpass)


@router.post("/users/activate")
def activate(payload: ActivateRequest) -> dict:
    return store.activate(payload.activationCode)


@router.post("/users/login")
def login(payload: LoginRequest) -> dict:
    return store.login(payload.loginname, payload.loginpass)


@router.post("/users/login/email-code")
def login_with_email_code(payload: EmailCodeLoginRequest) -> dict:
    return store.login_with_email_code(payload.email, payload.code)


@router.post("/users/change-password")
def change_password(payload: ChangePasswordRequest, current_user: dict = Depends(get_current_user_payload)) -> dict:
    uid = require_same_user(payload.uid, current_user)
    return store.change_password(uid, payload.oldPassword, payload.newPassword)


@router.post("/users/logout")
def logout(payload: UserActionRequest, current_user: dict = Depends(get_current_user_payload)) -> dict:
    uid = require_same_user(payload.uid, current_user)
    return store.logout(uid)


@router.get("/categories")
def list_categories() -> list[dict]:
    return store.list_categories()


@router.get("/books")
def list_books(
    category_id: str | None = None,
    name: str | None = None,
    author: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
) -> dict:
    return store.list_books(category_id, name, author, min_price, max_price, page, size)


@router.get("/books/{book_id}")
def get_book(book_id: str) -> dict:
    return store.get_book(book_id)


@router.get("/books/{book_id}/preview")
def get_book_preview(book_id: str) -> dict:
    return store.get_book_preview(book_id)


@router.get("/books/{book_id}/chapters")
def list_book_chapters(book_id: str) -> dict:
    return store.list_book_chapters(book_id)


@router.get("/books/{book_id}/chapters/{chapter_id}")
def get_book_chapter(book_id: str, chapter_id: str) -> dict:
    return store.get_book_chapter(book_id, chapter_id)


@router.post("/cart/items", status_code=status.HTTP_201_CREATED)
def add_cart_item(payload: CartAddRequest, current_user: dict = Depends(get_current_user_payload)) -> dict:
    uid = require_same_user(payload.uid, current_user)
    return store.add_cart_item(uid, payload.bid, payload.quantity)


@router.get("/cart")
def get_cart(uid: str, current_user: dict = Depends(get_current_user_payload)) -> dict:
    require_same_user(uid, current_user)
    return store.get_cart(uid)


@router.patch("/cart/items/{cart_item_id}")
def update_cart_item(cart_item_id: str, payload: CartUpdateRequest, current_user: dict = Depends(get_current_user_payload)) -> dict:
    uid = require_same_user(payload.uid, current_user)
    return store.update_cart_item(uid, cart_item_id, payload.quantity)


@router.delete("/cart/items/{cart_item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_cart_item(cart_item_id: str, uid: str, current_user: dict = Depends(get_current_user_payload)) -> Response:
    require_same_user(uid, current_user)
    store.delete_cart_item(uid, cart_item_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete("/cart/items", status_code=status.HTTP_204_NO_CONTENT)
def delete_cart_items(payload: CartBatchDeleteRequest, current_user: dict = Depends(get_current_user_payload)) -> Response:
    uid = require_same_user(payload.uid, current_user)
    store.delete_cart_items(uid, payload.cartItemIds)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/orders", status_code=status.HTTP_201_CREATED)
def create_order(payload: OrderCreateRequest, current_user: dict = Depends(get_current_user_payload)) -> dict:
    uid = require_same_user(payload.uid, current_user)
    return store.create_order(uid, payload.cartItemIds, payload.address)


@router.get("/orders")
def list_orders(
    uid: str,
    order_status: int | None = None,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
    current_user: dict = Depends(get_current_user_payload),
) -> dict:
    require_same_user(uid, current_user)
    return store.list_orders(uid, order_status, page, size)


@router.get("/orders/{order_id}")
def get_order(order_id: str, uid: str, current_user: dict = Depends(get_current_user_payload)) -> dict:
    require_same_user(uid, current_user)
    return store.get_order(uid, order_id)


@router.post("/orders/{order_id}/pay")
def pay_order(order_id: str, payload: UserActionRequest, current_user: dict = Depends(get_current_user_payload)) -> dict:
    uid = require_same_user(payload.uid, current_user)
    return store.pay_order(uid, order_id)


@router.post("/orders/{order_id}/alipay/pay")
def create_alipay_payment(
    order_id: str,
    payload: UserActionRequest,
    current_user: dict = Depends(get_current_user_payload),
) -> dict:
    uid = require_same_user(payload.uid, current_user)
    order = store.get_order(uid, order_id)
    if order["status"] != 1:
        raise HTTPException(status_code=409, detail="only unpaid orders can be paid")
    try:
        payment = AlipaySandboxService().create_page_pay_url(
            order_id=order["oid"],
            total=order["total"],
            subject=f"闲页 SPACE 订单 {order['oid']}",
        )
    except AlipayConfigError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    return {"orderId": order["oid"], **payment}


@router.post("/orders/{order_id}/ship")
def ship_order(order_id: str, payload: UserActionRequest, current_user: dict = Depends(get_current_user_payload)) -> dict:
    uid = require_same_user(payload.uid, current_user)
    return store.ship_order(uid, order_id)


@router.post("/orders/{order_id}/cancel")
def cancel_order(order_id: str, payload: UserActionRequest, current_user: dict = Depends(get_current_user_payload)) -> dict:
    uid = require_same_user(payload.uid, current_user)
    return store.cancel_order(uid, order_id)


@router.post("/orders/{order_id}/confirm")
def confirm_order(order_id: str, payload: UserActionRequest, current_user: dict = Depends(get_current_user_payload)) -> dict:
    uid = require_same_user(payload.uid, current_user)
    return store.confirm_order(uid, order_id)


@router.post("/admin/login")
def admin_login(payload: AdminLoginRequest) -> dict:
    return store.admin_login(payload.adminname, payload.adminpwd)


@router.post("/admin/logout")
def admin_logout(payload: AdminActionRequest) -> dict:
    return store.admin_logout(payload.adminId)


@router.get("/admin/categories")
def admin_list_categories() -> list[dict]:
    return store.list_categories()


@router.post("/admin/categories/root", status_code=status.HTTP_201_CREATED)
def admin_add_root_category(payload: AdminCategoryCreateRequest) -> dict:
    return store.admin_add_category(payload.adminId, payload.cname, payload.desc, payload.orderBy)


@router.post("/admin/categories/children", status_code=status.HTTP_201_CREATED)
def admin_add_child_category(payload: AdminChildCategoryCreateRequest) -> dict:
    return store.admin_add_category(payload.adminId, payload.cname, payload.desc, payload.orderBy, payload.pid)


@router.put("/admin/categories/{category_id}")
def admin_update_category(category_id: str, payload: AdminCategoryUpdateRequest) -> dict:
    updates = payload.model_dump(exclude={"adminId"})
    return store.admin_update_category(payload.adminId, category_id, updates)


@router.delete("/admin/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def admin_delete_category(category_id: str, adminId: str) -> Response:
    store.admin_delete_category(adminId, category_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/admin/books")
def admin_list_books(
    category_id: str | None = None,
    name: str | None = None,
    author: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
) -> dict:
    return store.list_books(category_id, name, author, min_price, max_price, page, size)


@router.post("/admin/books", status_code=status.HTTP_201_CREATED)
def admin_add_book(payload: AdminBookCreateRequest) -> dict:
    data = payload.model_dump(exclude={"adminId"})
    return store.admin_add_book(payload.adminId, data)


@router.put("/admin/books/{book_id}")
def admin_update_book(book_id: str, payload: AdminBookUpdateRequest) -> dict:
    updates = payload.model_dump(exclude={"adminId"})
    return store.admin_update_book(payload.adminId, book_id, updates)


@router.delete("/admin/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def admin_delete_book(book_id: str, adminId: str) -> Response:
    store.admin_delete_book(adminId, book_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/admin/books/{book_id}/chapters")
def admin_list_book_chapters(book_id: str) -> dict:
    return store.admin_list_book_chapters(book_id)


@router.get("/admin/books/{book_id}/chapters/{chapter_id}")
def admin_get_book_chapter(book_id: str, chapter_id: str) -> dict:
    return store.admin_get_book_chapter(book_id, chapter_id)


@router.post("/admin/books/{book_id}/chapters", status_code=status.HTTP_201_CREATED)
def admin_add_book_chapter(book_id: str, payload: AdminChapterCreateRequest) -> dict:
    data = payload.model_dump(exclude={"adminId"})
    return store.admin_add_book_chapter(payload.adminId, book_id, data)


@router.put("/admin/books/{book_id}/chapters/{chapter_id}")
def admin_update_book_chapter(book_id: str, chapter_id: str, payload: AdminChapterUpdateRequest) -> dict:
    updates = payload.model_dump(exclude={"adminId"})
    return store.admin_update_book_chapter(payload.adminId, book_id, chapter_id, updates)


@router.delete("/admin/books/{book_id}/chapters/{chapter_id}", status_code=status.HTTP_204_NO_CONTENT)
def admin_delete_book_chapter(book_id: str, chapter_id: str, adminId: str) -> Response:
    store.admin_delete_book_chapter(adminId, book_id, chapter_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/admin/orders")
def admin_list_orders(
    status_filter: int | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
) -> dict:
    return store.admin_list_orders(status_filter, page, size)


@router.get("/admin/orders/{order_id}")
def admin_get_order(order_id: str) -> dict:
    return store.admin_get_order(order_id)


@router.post("/admin/orders/{order_id}/ship")
def admin_ship_order(order_id: str, payload: AdminActionRequest) -> dict:
    return store.admin_ship_order(payload.adminId, order_id)


@router.post("/admin/orders/{order_id}/cancel")
def admin_cancel_order(order_id: str, payload: AdminActionRequest) -> dict:
    return store.admin_cancel_order(payload.adminId, order_id)


@router.post("/admin/orders/{order_id}/refund")
def admin_refund_order(order_id: str, payload: AdminRefundRequest) -> dict:
    store.require_admin(payload.adminId)
    order = store.admin_get_order(order_id)
    if order["status"] != 2:
        raise HTTPException(status_code=409, detail="only paid orders can be refunded")
    try:
        refund = AlipaySandboxService().refund(order_id=order["oid"], total=order["total"], reason=payload.reason)
    except AlipayConfigError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    refunded_order = store.admin_refund_order(payload.adminId, order_id)
    return {"order": refunded_order, "refund": refund}



