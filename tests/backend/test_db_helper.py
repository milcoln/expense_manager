import pytest
import uuid
from backend import db_helper, auth


@pytest.fixture(scope="module")
def test_user():
    username = f"pytest_user_{uuid.uuid4().hex[:6]}"
    password = "testpassword123"
    hashed = auth.hash_password(password)
    user_id = db_helper.create_user(username, hashed)
    user_dict = {"id": user_id, "username": username, "password": password}
    yield user_dict

    # Teardown
    db_helper.delete_expenses_for_date("2026-01-01", user_id)
    with db_helper.get_db_cursor(commit=True) as cur:
        cur.execute("DELETE FROM users WHERE id = %s", (user_id,))


def test_user_retrieval(test_user):
    user = db_helper.get_user_by_username(test_user["username"])
    assert user is not None
    assert user["id"] == test_user["id"]
    assert auth.verify_password(test_user["password"], user["hashed_password"]) is True


def test_insert_and_fetch_expenses(test_user):
    test_date = "2026-01-01"
    db_helper.delete_expenses_for_date(test_date, test_user["id"])
    db_helper.insert_expense(test_date, 50.0, "Food", "Lunch", test_user["id"])
    db_helper.insert_expense(test_date, 100.0, "Shopping", "Clothes", test_user["id"])

    expenses = db_helper.fetch_expenses_for_date(test_date, test_user["id"])
    assert len(expenses) == 2
    amounts = [e["amount"] for e in expenses]
    assert 50.0 in amounts
    assert 100.0 in amounts


def test_fetch_expenses_invalid_date(test_user):
    expenses = db_helper.fetch_expenses_for_date("9999-08-15", test_user["id"])
    assert len(expenses) == 0


def test_fetch_expense_summary(test_user):
    summary = db_helper.fetch_expense_summary("2026-01-01", "2026-01-31", test_user["id"])
    assert len(summary) >= 2
    cats = {row["category"]: row["total"] for row in summary}
    assert cats.get("Food") == 50.0
    assert cats.get("Shopping") == 100.0


def test_fetch_expense_summary_invalid_range(test_user):
    summary = db_helper.fetch_expense_summary("2099-01-01", "2099-12-31", test_user["id"])
    assert len(summary) == 0


def test_delete_expenses(test_user):
    test_date = "2026-01-01"
    db_helper.delete_expenses_for_date(test_date, test_user["id"])
    expenses = db_helper.fetch_expenses_for_date(test_date, test_user["id"])
    assert len(expenses) == 0
