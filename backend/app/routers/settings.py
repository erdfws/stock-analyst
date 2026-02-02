"""
Settings API Router
Endpoints for app configuration
"""
from fastapi import APIRouter, HTTPException
from app.database import get_setting, set_setting, get_all_settings
from app.services.ai_service import ai_service
from app.models.schemas import (
    SettingsUpdate, SettingsResponse,
    APIKeyValidation, APIKeyValidationResult
)

router = APIRouter()

@router.get("")
async def get_settings():
    """Get current settings"""
    settings = await get_all_settings()
    api_key = settings.get("google_api_key", "")
    tavily_key = settings.get("tavily_api_key", "")
    
    return {
        "google_api_key_set": bool(api_key),
        "tavily_api_key_set": bool(tavily_key),
        "selected_model": settings.get("selected_model", "gemini-2.0-flash"),
        "refresh_interval": int(settings.get("refresh_interval", 5)),
        "proxy_url": settings.get("proxy_url", ""),
        "available_models": ai_service.get_available_models()
    }

@router.put("")
async def update_settings(settings: SettingsUpdate):
    """Update settings"""
    if settings.google_api_key is not None:
        await set_setting("google_api_key", settings.google_api_key)
    
    if settings.tavily_api_key is not None:
        await set_setting("tavily_api_key", settings.tavily_api_key)
    
    if settings.selected_model is not None:
        await set_setting("selected_model", settings.selected_model)
    
    if settings.refresh_interval is not None:
        await set_setting("refresh_interval", str(settings.refresh_interval))
    
    if settings.proxy_url is not None:
        await set_setting("proxy_url", settings.proxy_url)
    
    return {"message": "Settings updated successfully"}

@router.post("/validate-key", response_model=APIKeyValidationResult)
async def validate_api_key(data: APIKeyValidation):
    """Validate a Google AI API key"""
    valid, message, models = await ai_service.validate_api_key(data.api_key)
    return APIKeyValidationResult(
        valid=valid,
        message=message,
        available_models=models if valid else None
    )

@router.get("/models")
async def get_available_models():
    """Get list of available AI models"""
    return {"models": ai_service.get_available_models()}
