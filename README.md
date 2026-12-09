# 💸 Personal Expense Manager

A full-stack personal expense tracking application with **user authentication**, **rich analytics**, and **cloud deployment** support.

Built with **Streamlit** (frontend) · **FastAPI** (backend) · **MySQL** (database)

---

## ✨ Features

### 🔐 Authentication
- User **Register** and **Login** with hashed passwords (bcrypt)
- JWT-based session tokens — expenses are **private per user**
- Auto session expiry and logout support

### 📅 Expense Tracking
- Date-based expense entry — pick any date to view / edit
- **Dynamic rows** — add as many entries as needed
- **Delete individual rows** on the fly
- One-click **Save** to the database

### 📊 Analytics Dashboard
- **Spending by Category** — interactive Plotly bar chart
- **Daily Trend** — line chart showing spend over selected period
- **Budget Tracker** — set your monthly budget per category with live progress bars (🟢🟡🔴)
- **Export to CSV** — download your expense data instantly

### 🛠️ Developer-Friendly
- Centralised config via `.env` (never hard-coded credentials)
- Structured logging with `logging_setup.py`
- Full `pytest` test suite
- `render.yaml` for one-click backend deployment

---

## 🗂️ Project Structure

```
expense_management/
│
├── frontend/
│   ├── app.py              # Entry-point (auth gate + tabs)
│   ├── auth_ui.py          # Login / Register page
│   ├── add_update_ui.py    # Add / Update tab (dynamic rows)
│   └── analytics_ui.py     # Analytics tab (charts, budgets, CSV)
│
├── backend/
│   ├── server.py           # FastAPI routes (auth + expenses + analytics)
│   ├── auth.py             # JWT helpers (create / verify token)
│   ├── db_helper.py        # MySQL query helpers (user-scoped)
│   ├── config.py           # Reads all settings from .env
│   └── logging_setup.py    # Centralised logging
│
├── database/
│   └── schema.sql          # Safe-to-run schema (CREATE IF NOT EXISTS)
│
├── tests/                  # Unit & integration tests (pytest)
├── .env.example            # Template — copy to .env and fill in values
├── render.yaml             # Render.com deployment config
├── requirements.txt
└── README.md
```

---

## ⚙️ Local Setup

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/expense-management-system.git
cd expense-management-system
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure environment
```bash
# Copy the example file and fill in your values
cp .env.example .env
```

Edit `.env`:
```
DB_HOST=localhost
DB_PORT=3306
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_NAME=expense_manager
JWT_SECRET=your_super_secret_key
```

> 💡 Generate a strong JWT secret:
> ```bash
> python -c "import secrets; print(secrets.token_hex(32))"
> ```

### 4. Apply the database schema
```bash
mysql -u root -p < database/schema.sql
```

### 5. Start the FastAPI backend
```bash
cd backend
uvicorn server:app --reload
```
API available at `http://localhost:8000` · Docs at `http://localhost:8000/docs`

### 6. Run the Streamlit frontend
```bash
cd frontend
streamlit run app.py
```
Opens at `http://localhost:8501`

---

## 🖥️ Using the App

1. **Register** a new account on the login page
2. **Login** → you'll see the main expense tabs
3. **Add / Update tab**: pick a date → add rows → save
4. **Analytics tab**: set a date range → click Get Analytics
   - View category breakdown, daily trend, budget progress
   - Export your data as CSV
5. **Logout** via the sidebar

---

## ☁️ Deployment

### Backend → Render (free tier)
1. Push your repo to GitHub
2. Go to [render.com](https://render.com) → New Web Service → connect your repo
3. Render will detect `render.yaml` automatically
4. Set the environment variables in the Render dashboard (same as your `.env`)

### Frontend → Streamlit Community Cloud (free)
1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Connect your GitHub repo
3. Set **Main file path** to `frontend/app.py`
4. Add secrets in the Streamlit Cloud dashboard:
   ```toml
   API_URL = "https://your-render-app.onrender.com"
   ```

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Streamlit |
| Backend | FastAPI |
| Database | MySQL |
| Auth | JWT (`python-jose`) + `bcrypt` |
| Charts | Plotly |
| Data | pandas |
| HTTP | requests |
| Tests | pytest |

---

## 📦 Requirements

See [`requirements.txt`](requirements.txt). Key packages:
```
streamlit · fastapi · uvicorn · mysql-connector-python
requests · pandas · plotly
python-jose[cryptography] · bcrypt · python-multipart · python-dotenv
```

---

## 🔒 Security Notes

- Passwords are **never stored in plain text** — bcrypt hashed
- `.env` is gitignored — your credentials stay local
- JWT tokens expire after 24 hours (configurable via `JWT_EXPIRE_MINUTES`)
- All expense queries are **scoped to the logged-in user** — no data leakage between users