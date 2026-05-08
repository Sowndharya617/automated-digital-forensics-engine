"""
FastAPI Application — AI-Driven Forensic Data Correlation Engine

Main entry point for the backend server.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
import sys

from api.routes import router as api_router

# ── Logging Configuration ───────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)-25s | %(message)s",
    datefmt="%H:%M:%S",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger("forensic-engine")

# ── FastAPI App ─────────────────────────────────────────────────
app = FastAPI(
    title="AI-Driven Crime Intelligence Platform",
    description="Real-time cybercrime analysis using ML-based anomaly detection, "
                "threat classification, graph correlation, criminal profiling, "
                "and explainable forensic intelligence.",
    version="3.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS ────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routes ──────────────────────────────────────────────────────
app.include_router(api_router)


@app.get("/")
async def root():
    """Root endpoint — system status."""
    return {
        "service": "AI-Driven Crime Intelligence Platform",
        "version": "3.0.0",
        "status": "operational",
        "endpoints": {
            "docs": "/docs",
            "health": "/api/health",
            "upload": "POST /api/upload-data",
            "generate_demo": "POST /api/generate-demo",
            "preprocess": "POST /api/preprocess?dataset_id=...",
            "analyze": "POST /api/analyze?dataset_id=...",
            "results": "GET /api/get-results/{dataset_id}",
            "profiles": "GET /api/profiles/{dataset_id}",
            "human_alerts": "GET /api/human-alerts/{dataset_id}",
            "correlation_cases": "GET /api/correlation-cases/{dataset_id}",
            "quick_analyze": "POST /api/quick-analyze",
            "login": "POST /api/auth/login",
        },
    }


@app.on_event("startup")
async def startup():
    logger.info("==================================================")
    logger.info("  AI-Driven Crime Intelligence Platform v3.0")
    logger.info("  Starting up...")
    logger.info("==================================================")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
