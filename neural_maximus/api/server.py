"""
Neural Maximus Engine - API Server
Compatible Ollama & OpenAI
"""

import json
import time
import uuid
from typing import Optional, List
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import yaml

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from neural_maximus.core.engine import NeuralMaximus

# Load config
CONFIG_PATH = Path(__file__).parent.parent.parent / "config.yaml"
with open(CONFIG_PATH) as f:
    CONFIG = yaml.safe_load(f)

# App
app = FastAPI(
    title="Neural Maximus Engine",
    description="Moteur IA Local - Compatible Ollama/OpenAI",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Engine
engine: Optional[NeuralMaximus] = None

def get_engine() -> NeuralMaximus:
    global engine
    if engine is None:
        engine = NeuralMaximus(str(CONFIG_PATH))
        engine.initialize()
    return engine

# Models
class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    model: str = "neural-maximus"
    messages: List[Message]
    stream: bool = False
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None

class GenerateRequest(BaseModel):
    model: str = "neural-maximus"
    prompt: str
    stream: bool = False
    temperature: Optional[float] = None

# Routes - Root
@app.get("/")
async def root():
    return {"name": "Neural Maximus Engine", "version": "1.0.0", "status": "running"}

@app.get("/api/version")
async def version():
    return {"version": "1.0.0"}

# Routes - Ollama Compatible
@app.get("/api/tags")
async def list_models():
    return {
        "models": [{
            "name": "neural-maximus:latest",
            "model": "neural-maximus",
            "size": 400000000,
            "digest": "nexus-engine-v1"
        }]
    }

@app.post("/api/generate")
async def ollama_generate(req: GenerateRequest):
    eng = get_engine()
    
    if req.stream:
        async def stream():
            for chunk in eng.generate(req.prompt, stream=True):
                yield json.dumps({"model": "neural-maximus", "response": chunk, "done": False}) + "\n"
            yield json.dumps({"model": "neural-maximus", "response": "", "done": True}) + "\n"
        return StreamingResponse(stream(), media_type="application/x-ndjson")
    
    response = eng.generate(req.prompt)
    return {"model": "neural-maximus", "response": response, "done": True}

@app.post("/api/chat")
async def ollama_chat(req: ChatRequest):
    eng = get_engine()
    messages = [{"role": m.role, "content": m.content} for m in req.messages]
    
    if req.stream:
        async def stream():
            for chunk in eng.chat(messages, stream=True):
                yield json.dumps({"model": "neural-maximus", "message": {"role": "assistant", "content": chunk}, "done": False}) + "\n"
            yield json.dumps({"model": "neural-maximus", "done": True}) + "\n"
        return StreamingResponse(stream(), media_type="application/x-ndjson")
    
    response = eng.chat(messages)
    return {"model": "neural-maximus", "message": {"role": "assistant", "content": response}, "done": True}

# Routes - OpenAI Compatible
@app.get("/v1/models")
async def openai_models():
    return {
        "data": [{
            "id": "neural-maximus",
            "object": "model",
            "owned_by": "neural-maximus-engine"
        }]
    }

@app.post("/v1/chat/completions")
async def openai_chat(req: ChatRequest):
    eng = get_engine()
    messages = [{"role": m.role, "content": m.content} for m in req.messages]
    
    if req.stream:
        async def stream():
            for chunk in eng.chat(messages, stream=True):
                data = {
                    "id": f"chatcmpl-{uuid.uuid4().hex[:8]}",
                    "object": "chat.completion.chunk",
                    "created": int(time.time()),
                    "model": "neural-maximus",
                    "choices": [{"index": 0, "delta": {"content": chunk}, "finish_reason": None}]
                }
                yield f"data: {json.dumps(data)}\n\n"
            yield "data: [DONE]\n\n"
        return StreamingResponse(stream(), media_type="text/event-stream")
    
    response = eng.chat(messages)
    return {
        "id": f"chatcmpl-{uuid.uuid4().hex[:8]}",
        "object": "chat.completion",
        "created": int(time.time()),
        "model": "neural-maximus",
        "choices": [{"index": 0, "message": {"role": "assistant", "content": response}, "finish_reason": "stop"}],
        "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
    }

@app.post("/v1/completions")
async def openai_completions(req: GenerateRequest):
    eng = get_engine()
    
    if req.stream:
        async def stream():
            for chunk in eng.generate(req.prompt, stream=True):
                data = {"id": f"cmpl-{uuid.uuid4().hex[:8]}", "object": "text_completion.chunk", "created": int(time.time()), "model": "neural-maximus", "choices": [{"text": chunk, "index": 0}]}
                yield f"data: {json.dumps(data)}\n\n"
            yield "data: [DONE]\n\n"
        return StreamingResponse(stream(), media_type="text/event-stream")
    
    response = eng.generate(req.prompt)
    return {
        "id": f"cmpl-{uuid.uuid4().hex[:8]}",
        "object": "text_completion",
        "created": int(time.time()),
        "model": "neural-maximus",
        "choices": [{"text": response, "index": 0, "finish_reason": "stop"}]
    }

# Health
@app.get("/health")
async def health():
    return {"status": "healthy"}

# Main
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=CONFIG["api"]["host"], port=CONFIG["api"]["port"])
