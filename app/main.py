from fastapi import FastAPI
from api.v1 import chat, health, metrics
app = FastAPI(title="LLM Gateway Core")

app.include_router(chat.app, prefix="/v1")
app.include_router(health.app, prefix="/v1")
app.include_router(metrics.app, prefix="/v1")