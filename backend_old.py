from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

# Summarization
try:
    from transformers import pipeline
    HAS_TRANSFORMERS = True
except ImportError:
    HAS_TRANSFORMERS = False

# Translation (REPLACEMENT)
from deep_translator import GoogleTranslator

import database as db

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------- MODELS -----------

class SummarizeRequest(BaseModel):
    content: str

class TranslateRequest(BaseModel):
    content: str
    target_lang: str

# ----------- LANGUAGE MAP -----------

LANGUAGE_CODES = {
    "English": "en",

    # Existing
    "Spanish": "es",
    "French": "fr",
    "German": "de",
    "Italian": "it",
    "Portuguese": "pt",
    "Japanese": "ja",
    "Chinese": "zh-CN",
    "Korean": "ko",
    "Russian": "ru",
    "Arabic": "ar",

    # 🔥 Added Indian languages
    "Hindi": "hi",
    "Kannada": "kn",
    "Tamil": "ta",
    "Telugu": "te",
    "Malayalam": "ml",
    "Bengali": "bn",
    "Punjabi": "pa",
    "Odia": "or",
    "Urdu": "ur",
    
}

# ----------- INIT MODELS -----------

summarizer = None

if HAS_TRANSFORMERS:
    try:
        # 🔥 Use lighter model (IMPORTANT)
        summarizer = pipeline(
            "summarization",
            model="sshleifer/distilbart-cnn-12-6"
        )
        print("✅ Summarizer loaded")
    except Exception as e:
        print(f"❌ Summarizer failed: {e}")
else:
    print("⚠️ transformers not installed")

# ----------- TRANSLATE -----------

@app.post("/translate")
async def translate(request: TranslateRequest):
    try:
        text = request.content.strip()

        if not text:
            return {"translated": ""}

        # 🔥 strict language check
        target_code = LANGUAGE_CODES.get(request.target_lang)
        if not target_code:
            return {"error": f"Unsupported language: {request.target_lang}"}

        translated = GoogleTranslator(
            source="auto",
            target=target_code
        ).translate(text)

        return {"translated": translated}

    except Exception as e:
        return {"error": str(e)}

# ----------- SUMMARIZE -----------

@app.post("/summarize")
async def summarize(request: SummarizeRequest):
    try:
        text = request.content.strip()

        if not text:
            return {"summary": ""}

        if not summarizer:
            return {"error": "Summarizer not available (check transformers install)"}

        # 🔥 truncate input (BART limitation)
        safe_text = text[:1000]

        result = summarizer(
            safe_text,
            max_length=120,
            min_length=30,
            do_sample=False
        )

        return {"summary": result[0]["summary_text"]}

    except Exception as e:
        return {"error": str(e)}

# ----------- AUTH -----------

class SignupRequest(BaseModel):
    email: str
    password: str
    name: str
    createdAt: str

class LoginRequest(BaseModel):
    email: str
    password: str

class UpdateUserRequest(BaseModel):
    name: str = None
    bio: str = None
    avatar: str = None
    gender: str = None

@app.post("/api/signup")
async def api_signup(request: SignupRequest):
    user = db.signup(request.email, request.password, request.name, request.createdAt)
    if user: return {"user": user}
    return {"error": "Email already exists"}

@app.post("/api/login")
async def api_login(request: LoginRequest):
    user = db.login(request.email, request.password)
    if user: return {"user": user}
    return {"error": "Invalid email or password"}

@app.put("/api/users/{user_id}")
async def api_update_user(user_id: str, request: UpdateUserRequest):
    updates = {k: v for k, v in request.dict().items() if v is not None}
    user = db.update_user(user_id, updates)
    return {"user": user}

@app.delete("/api/users/{user_id}")
async def api_delete_user(user_id: str):
    db.delete_user(user_id)
    return {"success": True}

class RequestOtpRequest(BaseModel):
    email: str

class VerifyOtpRequest(BaseModel):
    email: str
    otp: str
    newPassword: str

@app.post("/api/auth/request-otp")
async def api_request_otp(request: RequestOtpRequest):
    import random
    from datetime import datetime
    otp = str(random.randint(100000, 999999))
    print(f"--- EMAIL SIMULATION: Sending OTP {otp} to {request.email} ---")
    db.create_otp(request.email, otp, datetime.now().isoformat())
    return {"success": True, "message": "OTP sent (check console)"}

@app.post("/api/auth/verify-otp")
async def api_verify_otp(request: VerifyOtpRequest):
    success = db.verify_and_change_password(request.email, request.otp, request.newPassword)
    if success:
        return {"success": True}
    return {"error": "Invalid OTP or email"}

# ----------- NOTES -----------
@app.get("/api/notes/{user_id}")
async def api_get_notes(user_id: str):
    return {"notes": db.get_notes(user_id)}

@app.post("/api/notes")
async def api_create_note(request: dict):
    return {"note": db.create_note(request)}

@app.put("/api/notes/{note_id}")
async def api_update_note(note_id: str, request: dict):
    return {"note": db.update_note(note_id, request)}

@app.delete("/api/notes/{note_id}")
async def api_delete_note(note_id: str):
    db.delete_note(note_id)
    return {"success": True}

# ----------- TASKS -----------
@app.get("/api/tasks/{user_id}")
async def api_get_tasks(user_id: str):
    return {"tasks": db.get_tasks(user_id)}

@app.post("/api/tasks")
async def api_create_task(request: dict):
    return {"task": db.create_task(request)}

@app.put("/api/tasks/{task_id}")
async def api_update_task(task_id: str, request: dict):
    return {"task": db.update_task(task_id, request)}

@app.delete("/api/tasks/{task_id}")
async def api_delete_task(task_id: str):
    db.delete_task(task_id)
    return {"success": True}

# ----------- PLANNER -----------
@app.get("/api/planner/{user_id}")
async def api_get_planner(user_id: str):
    return {"items": db.get_planner(user_id)}

@app.post("/api/planner")
async def api_create_planner(request: dict):
    return {"item": db.create_planner(request)}

@app.put("/api/planner/{item_id}")
async def api_update_planner(item_id: str, request: dict):
    return {"item": db.update_planner(item_id, request)}

@app.delete("/api/planner/{item_id}")
async def api_delete_planner(item_id: str):
    db.delete_planner(item_id)
    return {"success": True}

# ----------- HEALTH -----------

@app.get("/health")
async def health():
    return {"status": "ok"}


# ----------- RUN -----------

if __name__ == "__main__":
    print("🚀 Starting backend...")
    print(f"Transformers available: {HAS_TRANSFORMERS}")
    uvicorn.run(app, host="127.0.0.1", port=8000)