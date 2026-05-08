"""
Controllers — thin orchestration layer between routes and services.
Handles validation, error wrapping, and response formatting.
"""
import logging
from typing import Dict, Any, Optional
from api.services import ForensicService

logger = logging.getLogger(__name__)

# Singleton service instance
_service = ForensicService()


def get_service() -> ForensicService:
    """Return the singleton ForensicService instance."""
    return _service


class DataController:
    """Handles data ingestion and preprocessing operations."""

    @staticmethod
    async def upload(file_content: bytes, filename: str) -> Dict[str, Any]:
        try:
            return await _service.upload_dataset(file_content, filename)
        except ValueError as e:
            logger.error(f"Upload failed: {e}")
            return {"status": "error", "message": str(e)}
        except Exception as e:
            logger.error(f"Unexpected upload error: {e}", exc_info=True)
            return {"status": "error", "message": "Internal server error during upload"}

    @staticmethod
    def generate_demo(num_records: int = 10000) -> Dict[str, Any]:
        try:
            return _service.generate_demo_dataset(num_records)
        except Exception as e:
            logger.error(f"Demo generation failed: {e}", exc_info=True)
            return {"status": "error", "message": str(e)}

    @staticmethod
    def preprocess(dataset_id: str) -> Dict[str, Any]:
        try:
            return _service.preprocess(dataset_id)
        except KeyError as e:
            return {"status": "error", "message": str(e)}
        except Exception as e:
            logger.error(f"Preprocessing failed: {e}", exc_info=True)
            return {"status": "error", "message": str(e)}


class AnalysisController:
    """Handles ML analysis and correlation operations."""

    @staticmethod
    def analyze(dataset_id: str) -> Dict[str, Any]:
        try:
            return _service.analyze(dataset_id)
        except KeyError as e:
            return {"status": "error", "message": str(e)}
        except Exception as e:
            logger.error(f"Analysis failed: {e}", exc_info=True)
            return {"status": "error", "message": f"Analysis failed: {str(e)}"}

    @staticmethod
    def get_dashboard(dataset_id: str) -> Dict[str, Any]:
        try:
            return _service.get_dashboard_stats(dataset_id)
        except KeyError as e:
            return {"status": "error", "message": str(e)}
        except Exception as e:
            logger.error(f"Dashboard stats failed: {e}", exc_info=True)
            return {"status": "error", "message": str(e)}

    @staticmethod
    def get_profiles(dataset_id: str) -> Dict[str, Any]:
        try:
            return _service.get_profiles(dataset_id)
        except KeyError as e:
            return {"status": "error", "message": str(e)}
        except Exception as e:
            logger.error(f"Profiles retrieval failed: {e}", exc_info=True)
            return {"status": "error", "message": str(e)}

    @staticmethod
    def get_human_alerts(dataset_id: str) -> Dict[str, Any]:
        try:
            return _service.get_human_alerts(dataset_id)
        except KeyError as e:
            return {"status": "error", "message": str(e)}
        except Exception as e:
            logger.error(f"Human alerts retrieval failed: {e}", exc_info=True)
            return {"status": "error", "message": str(e)}

    @staticmethod
    def get_correlation_cases(dataset_id: str) -> Dict[str, Any]:
        try:
            return _service.get_correlation_cases(dataset_id)
        except KeyError as e:
            return {"status": "error", "message": str(e)}
        except Exception as e:
            logger.error(f"Correlation cases retrieval failed: {e}", exc_info=True)
            return {"status": "error", "message": str(e)}


class AuthController:
    """Simple authentication (demo purposes)."""

    DEMO_USERS = {
        "admin": {"password": "admin123", "role": "admin", "name": "Dr. Sarah Chen"},
        "analyst": {"password": "analyst123", "role": "analyst", "name": "James Mitchell"},
    }

    @staticmethod
    def login(username: str, password: str) -> Dict[str, Any]:
        user = AuthController.DEMO_USERS.get(username)
        if not user or user["password"] != password:
            return {"status": "error", "message": "Invalid credentials"}

        return {
            "status": "success",
            "access_token": f"demo_token_{username}_2024",
            "token_type": "bearer",
            "user": {
                "username": username,
                "name": user["name"],
                "role": user["role"],
            },
        }
