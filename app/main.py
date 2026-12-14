from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import router
from app.config import settings
from app.api.research_routes import router as research_router
from pathlib import Path

from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.reports_dir.mkdir(
        parents=True,
        exist_ok=True,
    )
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "A multi-agent AI research assistant designed "
        "to plan research, collect information, analyze "
        "sources, and generate professional reports "
        "with citations."
    ),
    lifespan=lifespan,
)


app.include_router(router)
app.include_router(research_router)


@app.get("/", tags=["System"])
def root():
    return {
        "message": "Welcome to AI Research Assistant",
        "version": settings.app_version,
        "documentation": "/docs",
        "health_check": "/api/v1/health",
    }


BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

app.mount(
    "/static",
    StaticFiles(directory=str(FRONTEND_DIR)),
    name="static",
)


@app.get("/dashboard", include_in_schema=False)
def dashboard():
    return FileResponse(FRONTEND_DIR / "index.html")
