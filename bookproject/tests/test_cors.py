from fastapi.testclient import TestClient

from main import app


def test_h5_frontend_can_call_api_with_cors_preflight():
    client = TestClient(app)

    response = client.options(
        "/books",
        headers={
            "Origin": "http://127.0.0.1:5173",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "*"
