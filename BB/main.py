import os
import sqlite3
import secrets
from fastapi import FastAPI, Header, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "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")
groq_client = Groq(api_key=GROQ_API_KEY)

app = FastAPI(
    title="BCHW API System",
    description="Custom AI API System powered by Groq Backend Engine",
    version="1.0.0"
)

# ----------------------------------------------------
# CORS SETUP (Browser akka backend waamuu danda'uuf)
# ----------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------------------------------------------
# DATABASE SETUP (SQLite)
# ----------------------------------------------------
DB_NAME = "bchw_system.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bchw_keys (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_name TEXT NOT NULL,
            api_key TEXT UNIQUE NOT NULL,
            is_active INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

init_db()

# ----------------------------------------------------
# REQUEST MODELS
# ----------------------------------------------------
class KeyGenerateRequest(BaseModel):
    client_name: str

class ChatRequest(BaseModel):
    prompt: str
    model: str = "openai/gpt-oss-20b"
    system_prompt: str = (
        "You are BCHW AI, a helpful and smart AI assistant created by BCHW API. "
        "You fluently understand and answer in Afaan Oromoo, English, and Amharic. "
        "Always respond in the exact same language used by the user."
    )

# ----------------------------------------------------
# AUTHENTICATION DEPENDENCY
# ----------------------------------------------------
def verify_bchw_key(authorization: str = Header(...)):
    token = authorization.replace("Bearer ", "").strip()
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT is_active FROM bchw_keys WHERE api_key = ?", (token,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="BCHW API Key dogoggoraa ykn kan hin jirre!"
        )
    if row[0] != 1:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="BCHW API Key kun hojiidhaa ala ta'eera (Inactive)!"
        )
    return token

# ----------------------------------------------------
# API ENDPOINTS
# ----------------------------------------------------

@app.get("/")
def root():
    return {"message": "BCHW API Service is up and running!"}

@app.post("/api/v1/keys/generate")
def generate_bchw_key(payload: KeyGenerateRequest):
    random_bytes = secrets.token_hex(16)
    new_key = f"bchw_live_{random_bytes}"
    
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO bchw_keys (client_name, api_key) VALUES (?, ?)",
            (payload.client_name, new_key)
        )
        conn.commit()
        conn.close()
        
        return {
            "status": "success",
            "client_name": payload.client_name,
            "bchw_api_key": new_key
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/chat/completions")
def chat_completions(payload: ChatRequest, token: str = Depends(verify_bchw_key)):
    try:
        completion = groq_client.chat.completions.create(
            model=payload.model,
            messages=[
                {"role": "system", "content": payload.system_prompt},
                {"role": "user", "content": payload.prompt}
            ]
        )
        
        return {
            "status": "success",
            "provider": "BCHW API",
            "model": payload.model,
            "response": completion.choices[0].message.content
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Groq Backend Error: {str(e)}")