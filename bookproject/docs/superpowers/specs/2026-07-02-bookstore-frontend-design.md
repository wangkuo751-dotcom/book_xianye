# Bookstore Frontend API Design

## Goal

Build the member-facing bookstore API in FastAPI so the core flow works: register, activate, login, browse categories and books, manage a cart, create orders, pay orders, cancel orders, and confirm receipt.

## Scope

This phase implements the front desk member features only. Admin management will be added later. Data is stored in an in-memory repository so the API is easy to run and can later be replaced by a database repository without changing routes.

## Architecture

The app is split by feature under `app/`: schemas define request and response models, a store module owns in-memory data, routers expose FastAPI endpoints, and `main.py` assembles the application. Tests use FastAPI's `TestClient` to verify the public API.

## Modules

- Users: register, activate, login, change password, logout.
- Categories: list all categories.
- Books: list by category, name, or search conditions; get book details.
- Cart: add item, view cart, update quantity, delete one item, delete many items.
- Orders: create order from selected cart items, list my orders, get details, pay, cancel, confirm receipt.

## Order Status

- `1`: unpaid.
- `2`: paid and waiting for shipment.
- `3`: shipped and waiting for receipt.
- `4`: completed.
- `5`: cancelled.

## Testing

Tests cover one complete happy path and key error paths. The first implementation uses seeded categories and books so the front-end flow can be exercised immediately.
