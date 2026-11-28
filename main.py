
from fastapi import FastAPI
from pydantic import BaseModel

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
    return {
        "reply": "Hello! Welcome to Abuya AI.",
        "message_received": request.message
    }
@app.get("/health")
def health():
    return {
        "status": "healthy",
        "project": "Abuya AI",
        "version": "0.1.0"
    }

