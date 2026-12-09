import uuid
import pytest
from fastapi.testclient import TestClient
from backend.server import app
from backend import db_helper

client = TestClient(app)


def test_auth_and_expense_lifecycle():
    username = f"api_user_{uuid.uuid4().hex[:6]}"
    password = "apipassword123"
    test_date = "2026-03-15"

    # 1. Register
    reg_res = client.post("/register", json={"username": username, "password": password})
    assert reg_res.status_code == 201

    # 2. Duplicate registration
    dup_res = client.post("/register", json={"username": username, "password": password})
    assert dup_res.status_code == 400

    # 3. Login
    login_res = client.post("/login", data={"username": username, "password": password})
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 4. Bad Login
    bad_res = client.post("/login", data={"username": username, "password": "wrong"})
    assert bad_res.status_code == 401

    # 5. Add Expenses
    payload = [
        {"amount": 25.0, "category": "Food", "notes": "Snacks"},
        {"amount": 75.0, "category": "Shopping", "notes": "Books"}
    ]
    add_res = client.post(f"/expenses/{test_date}", json=payload, headers=headers)
    assert add_res.status_code == 200

    # 6. Fetch Expenses
    get_res = client.get(f"/expenses/{test_date}", headers=headers)
    assert get_res.status_code == 200
    items = get_res.json()
    assert len(items) == 2

    # 7. Analytics
    analytics_res = client.post(
        "/analytics/",
        json={"start_date": "2026-03-01", "end_date": "2026-03-31"},
        headers=headers
    )
    assert analytics_res.status_code == 200
    breakdown = analytics_res.json()
    assert breakdown["Food"]["total"] == 25.0

    # 8. Monthly Trend
    trend_res = client.post(
        "/analytics/monthly-trend",
        json={"start_date": "2026-03-01", "end_date": "2026-03-31"},
        headers=headers
    )
    assert trend_res.status_code == 200
    assert len(trend_res.json()) == 1

    # Teardown
    user = db_helper.get_user_by_username(username)
    if user:
        db_helper.delete_expenses_for_date(test_date, user["id"])
        with db_helper.get_db_cursor(commit=True) as cur:
            cur.execute("DELETE FROM users WHERE id = %s", (user["id"],))

