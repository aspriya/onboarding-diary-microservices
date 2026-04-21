from fastapi import FastAPI

from app.routes import router

app = FastAPI(title="Checklist Service", version="1.0.0")

app.include_router(router)


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "checklists"}
