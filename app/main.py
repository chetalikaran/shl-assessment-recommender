from fastapi import FastAPI
from app.schemas import ChatRequest, ChatResponse
from app.agent import SHLAgent

app = FastAPI(title="SHL Assessment Recommender")

agent = SHLAgent()


@app.get("/")
def root():
    return {"status": "ok", "message": "SHL Assessment Recommender API is running"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    messages = [msg.model_dump() for msg in request.messages]
    return agent.handle_chat(messages)