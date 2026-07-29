from fastapi import APIRouter

from app.config import get_settings

router = APIRouter()


@router.get("/status")
def integrations_status():
    settings = get_settings()
    connected = bool(settings.gmail_address and settings.gmail_app_password)
    return {
        "demo_mode": settings.demo_mode,
        "gmail": {
            "status": "connected" if connected else "not_connected",
            "account_label": settings.gmail_address if connected else None,
        },
    }
