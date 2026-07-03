from fastapi import FastAPI, Request, Form, Depends
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from db import init_db, get_db
from auth import hash_password, verify_password, create_session, get_current_user

app = FastAPI(title="IRO - Issues Reporting Outlet")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

init_db()

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    user = get_current_user(request)
    return templates.TemplateResponse("home.html", {"request": request, "user": user})

# ---------- REGISTER ----------
@app.get("/register", response_class=HTMLResponse)
def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request, "error": None})

@app.post("/register")
def register(username: str = Form(...), password: str = Form(...), role: str = Form(...)):
    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            (username, hash_password(password), role)
        )
        conn.commit()
    except Exception:
        conn.close()
        return RedirectResponse("/register?error=1", status_code=303)
    conn.close()
    return RedirectResponse("/login", status_code=303)

# ---------- LOGIN ----------
@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "error": None})

@app.post("/login")
def login(username: str = Form(...), password: str = Form(...)):
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    conn.close()
    if not user or not verify_password(password, user["password_hash"]):
        return RedirectResponse("/login?error=1", status_code=303)
    token = create_session(user["id"])
    resp = RedirectResponse("/dashboard", status_code=303)
    resp.set_cookie("session_token", token, httponly=True)
    return resp

@app.get("/logout")
def logout():
    resp = RedirectResponse("/", status_code=303)
    resp.delete_cookie("session_token")
    return resp

# ---------- SUBMIT REPORT ----------
@app.get("/submit", response_class=HTMLResponse)
def submit_page(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=303)
    return templates.TemplateResponse("submit.html", {"request": request, "user": user})

@app.post("/submit")
def submit_report(request: Request, category: str = Form(...), description: str = Form(...), anonymous: str = Form(None)):
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=303)
    is_anon = 1 if anonymous == "on" else 0
    conn = get_db()
    conn.execute(
        "INSERT INTO reports (user_id, category, description, anonymous) VALUES (?, ?, ?, ?)",
        (None if is_anon else user["id"], category, description, is_anon)
    )
    conn.commit()
    conn.close()
    return RedirectResponse("/dashboard", status_code=303)

# ---------- DASHBOARD ----------
@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse("/login", status_code=303)
    conn = get_db()
    reports = conn.execute(
        "SELECT * FROM reports WHERE user_id = ? ORDER BY created_at DESC", (user["id"],)
    ).fetchall()
    conn.close()
    return templates.TemplateResponse("dashboard.html", {"request": request, "user": user, "reports": reports})

# ---------- ADMIN ----------
@app.get("/admin", response_class=HTMLResponse)
def admin_page(request: Request):
    user = get_current_user(request)
    if not user or user["role"] != "admin":
        return RedirectResponse("/login", status_code=303)
    conn = get_db()
    reports = conn.execute("SELECT * FROM reports ORDER BY created_at DESC").fetchall()
    conn.close()
    return templates.TemplateResponse("admin.html", {"request": request, "user": user, "reports": reports})

@app.post("/admin/update/{report_id}")
def update_status(report_id: int, status: str = Form(...)):
    conn = get_db()
    conn.execute("UPDATE reports SET status = ? WHERE id = ?", (status, report_id))
    conn.commit()
    conn.close()
    return RedirectResponse("/admin", status_code=303)
