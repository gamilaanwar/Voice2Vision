from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import init_db
from app.api import meetings, actions, conflicts, email, integrations

settings = get_settings()

app = FastAPI(
    title="Voice2Vision API",
    description="AI Meeting Intelligence & Action Planning Agent",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/api/health")
def health():
    return {"status": "ok", "demo_mode": settings.demo_mode}


app.include_router(meetings.router, prefix="/api/meetings", tags=["meetings"])
app.include_router(actions.router, prefix="/api/actions", tags=["actions"])
app.include_router(conflicts.router, prefix="/api/conflicts", tags=["conflicts"])
app.include_router(email.router, prefix="/api", tags=["email"])
app.include_router(integrations.router, prefix="/api/integrations", tags=["integrations"])
