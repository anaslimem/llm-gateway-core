from fastapi import APIRouter

app = APIRouter(prefix="/health", tags=["health"])

@app.get("")
async def health_check():
    return {"status": "ok"}