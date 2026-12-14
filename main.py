import os
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from backend.app.config import settings, BASE_DIR, DATA_DIR, UPLOADS_DIR
from backend.app.database import engine, Base, SessionLocal
from backend.app.utils.seed_data import seed_initial_data
from backend.app.utils.sample_generator import generate_sample_images
from backend.app.engine.ml_engine import MLFraudClassifier

# Import routers
from backend.app.routers import (
    auth_router,
    scan_router,
    qr_router,
    lookup_router,
    report_router,
    history_router,
    quiz_router,
    admin_router
)

# 1. Initialize DB tables
Base.metadata.create_all(bind=engine)

# 2. Seed initial data & samples on startup
try:
    with SessionLocal() as db:
        seed_initial_data(db)
    generate_sample_images()
    MLFraudClassifier.get_model() # Ensure model is trained & cached
except Exception as e:
    print(f"Startup initialization note: {e}")

# 3. Create FastAPI app
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Full-stack AI/Heuristic fraud detection platform for UPI payments, screenshots & QR scams"
)

# 4. CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 5. Include API routers
app.include_router(auth_router.router, prefix=settings.API_V1_STR)
app.include_router(scan_router.router, prefix=settings.API_V1_STR)
app.include_router(qr_router.router, prefix=settings.API_V1_STR)
app.include_router(lookup_router.router, prefix=settings.API_V1_STR)
app.include_router(report_router.router, prefix=settings.API_V1_STR)
app.include_router(history_router.router, prefix=settings.API_V1_STR)
app.include_router(quiz_router.router, prefix=settings.API_V1_STR)
app.include_router(admin_router.router, prefix=settings.API_V1_STR)

# 6. Static files mounting
frontend_dir = BASE_DIR / "frontend"
assets_dir = frontend_dir / "assets"

if assets_dir.exists():
    app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

if UPLOADS_DIR.exists():
    app.mount("/data/uploads", StaticFiles(directory=str(UPLOADS_DIR)), name="uploads")

if (frontend_dir / "css").exists():
    app.mount("/css", StaticFiles(directory=str(frontend_dir / "css")), name="css")

if (frontend_dir / "js").exists():
    app.mount("/js", StaticFiles(directory=str(frontend_dir / "js")), name="js")

# 7. Serve single-page application at root
@app.get("/")
def serve_index():
    return FileResponse(frontend_dir / "index.html")

@app.get("/health")
def health_check():
    return {
        "status": "online",
        "app": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "engine": "Heuristic Rule Engine + Scikit-Learn Ensemble"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app.main:app", host="127.0.0.1", port=8000, reload=True)
