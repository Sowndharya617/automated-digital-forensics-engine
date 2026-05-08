"""
API Routes — FastAPI endpoint definitions.
Clean REST API with proper request/response handling.
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, Query
from typing import Optional
import logging

from api.controllers import DataController, AnalysisController, AuthController
from api.models import LoginRequest

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["Forensic Analysis"])


# ── Health Check ────────────────────────────────────────────────
@router.get("/health")
async def health_check():
    """System health status."""
    return {"status": "healthy", "service": "Forensic AI Correlation Engine"}


# ── Authentication ──────────────────────────────────────────────
@router.post("/auth/login")
async def login(request: LoginRequest):
    """Authenticate user and return access token."""
    try:
        result = AuthController.login(request.username, request.password)
        if result.get("status") == "error":
            raise HTTPException(status_code=401, detail=result["message"])
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


# ── Data Ingestion ──────────────────────────────────────────────
@router.post("/upload-data")
async def upload_data(file: UploadFile = File(...)):
    """Upload a CSV dataset for analysis."""
    try:
        if not file.filename.endswith(".csv"):
            raise HTTPException(status_code=400, detail="Only CSV files are supported")

        content = await file.read()
        if len(content) == 0:
            raise HTTPException(status_code=400, detail="Empty file")

        result = await DataController.upload(content, file.filename)
        if result.get("status") == "error":
            raise HTTPException(status_code=400, detail=result["message"])
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error during upload")


@router.post("/generate-demo")
async def generate_demo(num_records: int = Query(default=10000, ge=100, le=100000)):
    """Generate a demo dataset for testing."""
    try:
        result = DataController.generate_demo(num_records)
        if result.get("status") == "error":
            raise HTTPException(status_code=500, detail=result["message"])
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Demo generation error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error during demo generation")


# ── Preprocessing ───────────────────────────────────────────────
@router.post("/preprocess")
async def preprocess_data(dataset_id: str = Query(...)):
    """Run preprocessing pipeline on uploaded dataset."""
    try:
        result = DataController.preprocess(dataset_id)
        if result.get("status") == "error":
            raise HTTPException(status_code=404, detail=result["message"])
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Preprocess error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error during preprocessing")


# ── Analysis ────────────────────────────────────────────────────
@router.post("/analyze")
async def analyze_data(dataset_id: str = Query(...)):
    """Run full ML analysis pipeline (preprocessing + models + graph)."""
    try:
        result = AnalysisController.analyze(dataset_id)
        if result.get("status") == "error":
            raise HTTPException(status_code=500, detail=result["message"])
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Analysis error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error during analysis")


# ── Results ─────────────────────────────────────────────────────
@router.get("/get-results/{dataset_id}")
async def get_results(dataset_id: str):
    """Get dashboard statistics for an analyzed dataset."""
    try:
        result = AnalysisController.get_dashboard(dataset_id)
        if result.get("status") == "error":
            raise HTTPException(status_code=404, detail=result["message"])
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Results error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


# ── Criminal Profiles ──────────────────────────────────────────
@router.get("/profiles/{dataset_id}")
async def get_profiles(dataset_id: str):
    """Get criminal profiles for an analyzed dataset."""
    try:
        result = AnalysisController.get_profiles(dataset_id)
        if result.get("status") == "error":
            raise HTTPException(status_code=404, detail=result["message"])
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Profiles error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


# ── Human-Readable Alerts ──────────────────────────────────────
@router.get("/human-alerts/{dataset_id}")
async def get_human_alerts(dataset_id: str):
    """Get human-readable alert explanations."""
    try:
        result = AnalysisController.get_human_alerts(dataset_id)
        if result.get("status") == "error":
            raise HTTPException(status_code=404, detail=result["message"])
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Human alerts error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


# ── Correlation Cases ──────────────────────────────────────────
@router.get("/correlation-cases/{dataset_id}")
async def get_correlation_cases(dataset_id: str):
    """Get explainable correlation cases."""
    try:
        result = AnalysisController.get_correlation_cases(dataset_id)
        if result.get("status") == "error":
            raise HTTPException(status_code=404, detail=result["message"])
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Correlation cases error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


# ── Combined Quick Analysis (upload + analyze in one step) ─────
@router.post("/quick-analyze")
async def quick_analyze(file: UploadFile = File(...)):
    """Upload and immediately analyze a CSV file."""
    try:
        if not file.filename.endswith(".csv"):
            raise HTTPException(status_code=400, detail="Only CSV files are supported")

        content = await file.read()
        upload_result = await DataController.upload(content, file.filename)
        if upload_result.get("status") == "error":
            raise HTTPException(status_code=400, detail=upload_result["message"])

        dataset_id = upload_result["dataset_id"]
        analysis_result = AnalysisController.analyze(dataset_id)
        if analysis_result.get("status") == "error":
            raise HTTPException(status_code=500, detail=analysis_result["message"])

        return analysis_result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Quick analyze error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error during quick analysis")
