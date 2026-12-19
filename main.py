from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from nlp_engine import FAQChatbotEngine
import os

app = FastAPI(
    title="CodeAlpha FAQ Chatbot",
    description="Hybrid NLP FAQ Chatbot using NLTK + TF-IDF Cosine Similarity with Groq AI Fallback",
    version="2.0.0",
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
FAQ_PATH = os.path.join(BASE_DIR, "data", "faqs.json")

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# Initialize Hybrid NLP + Groq engine on startup
chatbot_engine = FAQChatbotEngine(faq_path=FAQ_PATH, threshold=0.35)


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000, description="User question")


class ChatResponse(BaseModel):
    answer: str
    matched_question: str | None
    category: str
    confidence: float
    suggestions: list[str]


@app.get("/")
async def serve_frontend():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


@app.get("/api/faqs")
async def list_faqs():
    return {
        "total": len(chatbot_engine.faqs),
        "groq_enabled": chatbot_engine.groq_client is not None,
        "faqs": chatbot_engine.faqs,
    }


@app.post("/api/chat", response_model=ChatResponse)
async def chat_with_bot(request: ChatRequest):
    query = request.message.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")
    result = chatbot_engine.get_response(query)
    return ChatResponse(**result)
