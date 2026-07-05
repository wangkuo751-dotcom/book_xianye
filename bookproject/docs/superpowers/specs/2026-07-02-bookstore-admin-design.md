# Bookstore Admin API Design

## Goal

Add the administrator-facing bookstore API for selling operations: admin login/logout, category management, book management, and order management.

## Scope

This phase is backend-only. It exposes `/admin/...` API endpoints that share the current in-memory store with the member-facing API. Frontend page design will follow after these endpoints are verified.

## Admin Modules

- Admin account: login and logout.
- Category management: list categories, add root category, add child category, edit category, delete category.
- Book management: page/filter books, add book, edit book, delete book.
- Order management: page all orders, filter by status, view order detail, ship orders, cancel orders.

## API Shape

- `POST /admin/login`
- `POST /admin/logout`
- `GET /admin/categories`
- `POST /admin/categories/root`
- `POST /admin/categories/children`
- `PUT /admin/categories/{category_id}`
- `DELETE /admin/categories/{category_id}`
- `GET /admin/books`
- `POST /admin/books`
- `PUT /admin/books/{book_id}`
- `DELETE /admin/books/{book_id}`
- `GET /admin/orders`
- `GET /admin/orders/{order_id}`
- `POST /admin/orders/{order_id}/ship`
- `POST /admin/orders/{order_id}/cancel`

## Design Decisions

Admin endpoints use a seeded admin account in the in-memory store. A real auth token is out of scope for this teaching-stage API, so requests pass `adminId` where an action needs to identify the admin. Deleting a category fails if it has child categories or books, which prevents dangling book records. Deleting a book fails if the book appears in an existing order, preserving order history.
