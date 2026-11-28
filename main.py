
from fastapi import FastAPI
from pydantic import BaseModel
from ai_engine import generate_reply

app = FastAPI(
    title="Abuya AI",
    description="Independent AI research and development platform",
    version="0.1.0"
)

class ChatRequest(BaseModel):
    message: str

@app.get("/")
def home():
    return {
        "name": "Abuya AI",
        "version": "0.1.0",
        "status": "online"
    }

@app.post("/chat")
def chat(request: ChatRequest):
    reply = generate_reply(request.message)
    return {
        "reply": reply,
        "message_received": request.message
    }

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "project": "Abuya AI",
        "version": "0.1.0"
    }


