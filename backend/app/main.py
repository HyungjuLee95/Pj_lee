from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.database import init_database
from app.routers import auth, monitoring, oracle, sap_po, workspaces


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_database()
    scheduler = None
    if settings.enable_scheduler:
        from app.scheduler import build_scheduler

        scheduler = build_scheduler()
        scheduler.start()
    yield
    if scheduler:
        scheduler.shutdown(wait=False)


app = FastAPI(
    title="PO Pulse API",
    version="6.0.0",
    description="SAP PO monitoring, channel control, HRD, Audit and sync API",
    lifespan=lifespan,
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
app.include_router(sap_po.router)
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
