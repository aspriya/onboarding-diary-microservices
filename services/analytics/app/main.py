from fastapi import FastAPI

from .routes.analytics import router as analytics_router
from .routes.dashboard import router as dashboard_router
from .routes.manager import router as manager_router
from .routes.reports import router as reports_router
from .routes.search import router as search_router

app = FastAPI(
    title="Analytics Service",
    description="API Composition / Aggregator service for Onboarding Diary",
    version="1.0.0",
)

app.include_router(dashboard_router)
app.include_router(analytics_router)
app.include_router(search_router)
app.include_router(reports_router)
app.include_router(manager_router)


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "healthy", "service": "analytics"}
