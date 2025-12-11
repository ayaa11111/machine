from fastapi import FastAPI, Request, HTTPException, Form
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from passlib.context import CryptContext
from jose import jwt
from fpdf import FPDF


import os
from datetime import datetime

SECRET_KEY = "TON_SECRET_KEY"
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# --- Base données simulée ---
users_db = {}  # email -> {nom, password_hash}
messages_db = []  # liste des messages {user_email, role, message, timestamp}

# --- Auth utils ---
def verify_password(plain, hashed):
    return pwd_context.verify(plain, hashed)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_token(email: str):
    return jwt.encode({"sub": email}, SECRET_KEY)

def decode_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY)
        return payload.get("sub")
    except:
        return None

def get_current_user(token: str = Form(...)):
    email = decode_token(token)
    if not email or email not in users_db:
        raise HTTPException(401, "Token invalide")
    return email

# --- Routes ---
@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/register")
def register(nom: str = Form(...), email: str = Form(...), password: str = Form(...)):
    if email in users_db:
        raise HTTPException(400, "Email déjà utilisé")
    users_db[email] = {"nom": nom, "password_hash": get_password_hash(password)}
    return {"msg": "Utilisateur créé"}

@app.post("/login")
def login(email: str = Form(...), password: str = Form(...)):
    user = users_db.get(email)
    if not user or not verify_password(password, user["password_hash"]):
        raise HTTPException(401, "Email ou mot de passe incorrect")
    token = create_token(email)
    return {"access_token": token, "nom": user["nom"]}

@app.post("/chat")
def chat(message: str = Form(...), token: str = Form(...)):
    user_email = get_current_user(token)
    # Stocker message utilisateur
    messages_db.append({"user_email": user_email, "role": "user", "message": message, "timestamp": str(datetime.now())})
    # Logique simple chatbot
    response = f"Bot: Vous avez dit '{message}'"
    messages_db.append({"user_email": user_email, "role": "bot", "message": response, "timestamp": str(datetime.now())})
    return {"response": response}

@app.get("/history")
def history(token: str):
    user_email = decode_token(token)
    return [m for m in messages_db if m["user_email"] == user_email]

@app.get("/export_pdf")
def export_pdf(token: str):
    user_email = decode_token(token)
    msgs = [m for m in messages_db if m["user_email"] == user_email]

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    for m in msgs:
        pdf.multi_cell(0, 10, f"{m['role'].capitalize()}: {m['message']} ({m['timestamp']})")
    filename = "discussion.pdf"
    pdf.output(filename)
    return FileResponse(filename, media_type="application/pdf", filename=filename)
