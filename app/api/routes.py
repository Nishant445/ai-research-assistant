from fastapi import APIRouter

from app.config import settings

router = APIRouter(prefix="/api/v1", tags=["System"])


@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": settings.app_name,
        "version": settings.app_version,
        "environment": settings.app_env,
    }


@router.get("/config/status")
def configuration_status():
    return {
        "gemini_configured": bool(settings.gemini_api_key.get_secret_value()),
        "gemini_model_selected": bool(settings.gemini_model),
        "tavily_configured": bool(settings.tavily_api_key.get_secret_value()),
        "max_research_tasks": settings.max_research_tasks,
        "max_sources_per_task": settings.max_sources_per_task,
        "similarity_threshold": settings.similarity_threshold,
    }
