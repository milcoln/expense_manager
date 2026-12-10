import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from datetime import date
import db_helper
from typing import List, Optional
from pydantic import BaseModel
from auth import hash_password, verify_password, create_access_token, get_current_user

app = FastAPI(title="Personal Expense Manager API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ──────────────────────────── MODELS ───────────────────────────────────────

class Expense(BaseModel):
    amount: float
    category: str
    notes: Optional[str] = ""


class DateRange(BaseModel):
    start_date: date
    end_date: date


class RegisterRequest(BaseModel):
    username: str
    password: str


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/health/db")
def health_db():
    try:
        with db_helper.get_db_cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        return {"status": "ok", "host": db_helper.DB_HOST, "port": db_helper.DB_PORT}
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"DB connection failed ({db_helper.DB_HOST}:{db_helper.DB_PORT}): {e}",
        )


# ──────────────────────────── AUTH ROUTES ──────────────────────────────────

@app.post("/register", status_code=status.HTTP_201_CREATED)
def register(req: RegisterRequest):
    existing = db_helper.get_user_by_username(req.username)
    if existing:
        raise HTTPException(status_code=400, detail="Username already taken")
    hashed = hash_password(req.password)
    db_helper.create_user(req.username, hashed)
    return {"message": f"User '{req.username}' registered successfully"}


@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = db_helper.get_user_by_username(form_data.username)
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token({"sub": user["username"], "user_id": user["id"]})
    return {"access_token": token, "token_type": "bearer"}


# ──────────────────────────── EXPENSE ROUTES ───────────────────────────────

@app.get("/expenses/{expense_date}", response_model=List[Expense])
def get_expenses(expense_date: date, current_user: dict = Depends(get_current_user)):
    expenses = db_helper.fetch_expenses_for_date(expense_date, current_user["user_id"])
    if expenses is None:
        raise HTTPException(status_code=500, detail="Failed to retrieve expenses from the database.")
    return expenses


@app.post("/expenses/{expense_date}")
def add_or_update_expense(
    expense_date: date,
    expenses: List[Expense],
    current_user: dict = Depends(get_current_user)
):
    db_helper.delete_expenses_for_date(expense_date, current_user["user_id"])
    for expense in expenses:
        db_helper.insert_expense(
            expense_date, expense.amount, expense.category, expense.notes, current_user["user_id"]
        )
    return {"message": "Expenses updated successfully"}


# ──────────────────────────── ANALYTICS ROUTES ─────────────────────────────

@app.post("/analytics/")
def get_analytics(date_range: DateRange, current_user: dict = Depends(get_current_user)):
    data = db_helper.fetch_expense_summary(
        date_range.start_date, date_range.end_date, current_user["user_id"]
    )
    if data is None:
        raise HTTPException(status_code=500, detail="Failed to retrieve expense summary from the database.")

    total = sum(row["total"] for row in data)
    breakdown = {}
    for row in data:
        percentage = (row["total"] / total) * 100 if total != 0 else 0
        breakdown[row["category"]] = {"total": row["total"], "percentage": percentage}
    return breakdown


@app.post("/analytics/monthly-trend")
def get_monthly_trend(date_range: DateRange, current_user: dict = Depends(get_current_user)):
    data = db_helper.fetch_monthly_trend(
        date_range.start_date, date_range.end_date, current_user["user_id"]
    )
    if data is None:
        raise HTTPException(status_code=500, detail="Failed to retrieve monthly trend.")
    # Convert date objects to strings for JSON serialisation
    return [{"date": str(row["date"]), "total": row["total"]} for row in data]