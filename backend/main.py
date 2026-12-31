import os
import time
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

import database
from gemini import ModelError, ask
from pricing import MODELS, estimate_cost

load_dotenv()

DAILY_LIMIT = int(os.getenv("DAILY_LIMIT", "100"))
origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")


@asynccontextmanager
async def lifespan(app):
    database.create_tables()
    yield


app = FastAPI(title="AI Usage Monitor", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=2000, examples=["Explain what an invoice is in one sentence."])
    app_name: str = Field(default="playground", min_length=1, max_length=50)
    model: str = Field(default=MODELS[0], examples=[MODELS[0]])


@app.get("/models")
def list_models():
    return MODELS


@app.post("/chat")
def chat(request: ChatRequest):
    if request.model not in MODELS:
        raise HTTPException(400, f"Choose one of these models: {', '.join(MODELS)}")
    if database.count_today() >= DAILY_LIMIT:
        raise HTTPException(429, "The daily request limit has been reached. Try again tomorrow.")

    record = {"app_name": request.app_name, "model": request.model}
    started = time.perf_counter()
    try:
        reply, input_tokens, output_tokens = ask(request.model, request.prompt)
    except ModelError as error:
        latency_ms = round((time.perf_counter() - started) * 1000)
        database.save_request({**record, "latency_ms": latency_ms, "success": False, "error": str(error)})
        raise HTTPException(502, str(error))

    usage = {
        "latency_ms": round((time.perf_counter() - started) * 1000),
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "cost_usd": estimate_cost(request.model, input_tokens, output_tokens),
    }
    database.save_request({**record, **usage, "success": True})
    return {"reply": reply, **usage}


@app.get("/requests")
def list_requests(limit: int = Query(default=20, ge=1, le=100)):
    return database.recent_requests(limit)


@app.get("/stats")
def get_statistics(days: int = Query(default=14, ge=1, le=90)):
    return database.statistics(days)
