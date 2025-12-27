from fastapi import FastAPI
from app.api.v1 import chat, health, metrics
app = FastAPI(title="LLM Gateway Core")

@app.get("/")
async def root():
    return {"message": "LLM Gateway is running"}

app.include_router(chat.app, prefix="/api/v1")
app.include_router(health.app, prefix="/api/v1")
app.include_router(metrics.app, prefix="/api/v1")