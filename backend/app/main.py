import os
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from .database import Base, SessionLocal, engine
from .routers import (
    admin_router,
    assessments_router,
    auth_router,
    careers_router,
    mentor_router,
    recommendations_router,
    students_router,
)
from .seed import ensure_seeded_database


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        ensure_seeded_database(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="PathVeda AI — Career Guidance & Recommendation System",
    description="Python FastAPI + SQLAlchemy + Scikit-learn Hybrid TF-IDF Career Recommendation API",
    version="1.0.0",
    lifespan=lifespan,
)

cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health", tags=["System"])
def health_check():
    return {
        "status": "ok",
        "service": "PathVeda AI (Python FastAPI + Scikit-learn + React)",
    }


app.include_router(auth_router.router)
app.include_router(students_router.router)
app.include_router(assessments_router.router)
app.include_router(careers_router.router)
app.include_router(recommendations_router.router)
app.include_router(mentor_router.router)
app.include_router(admin_router.router)

# Serve built React frontend in single-process mode when frontend/dist exists
FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if FRONTEND_DIST.exists():
    assets_dir = FRONTEND_DIST / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_spa(full_path: str):
        if full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="API endpoint not found")
        target = FRONTEND_DIST / full_path
        if full_path and target.is_file():
            return FileResponse(str(target))
        return FileResponse(str(FRONTEND_DIST / "index.html"))
