from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.routers import audit, auth, channels, hrd, monitoring, oracle, workspaces


app = FastAPI(
    title="PO Pulse API",
    version="6.0.0",
    description="SAP PO monitoring, channel control, HRD, Audit and sync API",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(monitoring.router)
app.include_router(channels.router)
app.include_router(hrd.router)
app.include_router(audit.router)
app.include_router(oracle.router)
app.include_router(workspaces.router)


@app.get("/health", tags=["System"])
def health() -> dict:
    return {"status": "ok", "mode": "demo" if settings.demo_mode else "live"}


static_dir = Path(__file__).resolve().parents[1] / "static"
if static_dir.exists():
    assets_dir = static_dir / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def spa(full_path: str) -> FileResponse:
        candidate = static_dir / full_path
        if full_path and candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(static_dir / "index.html")
