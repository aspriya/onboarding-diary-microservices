from fastapi import FastAPI

from app.config import settings
from app.routes import router

app = FastAPI(title="Checklist Service", version="1.0.0")
app.state.jwt_secret = settings.JWT_SECRET
app.include_router(router)


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "checklists"}
