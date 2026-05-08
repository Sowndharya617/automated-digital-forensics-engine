"""
Pydantic models for request/response schemas.
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class ActivityType(str, Enum):
    LOGIN = "LOGIN"
    FAILED_LOGIN = "FAILED_LOGIN"
    DOWNLOAD = "DOWNLOAD"
    UPLOAD = "UPLOAD"
    PORT_SCAN = "PORT_SCAN"
    DATA_EXFILTRATION = "DATA_EXFILTRATION"
    EXECUTE_SCRIPT = "EXECUTE_SCRIPT"
    PRIVILEGE_ESCALATION = "PRIVILEGE_ESCALATION"
    LATERAL_MOVEMENT = "LATERAL_MOVEMENT"
    C2_COMMUNICATION = "C2_COMMUNICATION"


class ThreatSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


# ── Request Models ──────────────────────────────────────────────
class LoginRequest(BaseModel):
    username: str
    password: str


class PreprocessRequest(BaseModel):
    dataset_id: str
    options: Optional[Dict[str, Any]] = None


class AnalyzeRequest(BaseModel):
    dataset_id: str
    models: Optional[List[str]] = ["isolation_forest", "random_forest", "dbscan", "svm"]


# ── Response Models ─────────────────────────────────────────────
class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Dict[str, Any]


class UploadResponse(BaseModel):
    status: str
    dataset_id: str
    filename: str
    total_records: int
    columns: List[str]
    preview: List[Dict[str, Any]]


class PreprocessResponse(BaseModel):
    status: str
    dataset_id: str
    records_processed: int
    features_extracted: int
    cleaning_summary: Dict[str, Any]


class AlertItem(BaseModel):
    id: str
    timestamp: str
    user_id: str
    ip_address: str
    activity_type: str
    status: str
    risk_score: float
    anomaly_flag: int
    severity: str
    cluster_id: Optional[int] = None


class AnalysisResult(BaseModel):
    status: str
    dataset_id: str
    total_analyzed: int
    anomalies_detected: int
    high_risk_count: int
    suspicious_users: List[str]
    model_results: Dict[str, Any]
    correlation_score: float
    alerts: List[AlertItem]


class GraphNode(BaseModel):
    id: str
    label: str
    type: str  # user, ip, device, event
    risk_score: Optional[float] = 0.0
    metadata: Optional[Dict[str, Any]] = {}


class GraphEdge(BaseModel):
    source: str
    target: str
    weight: float
    relationship: str
    metadata: Optional[Dict[str, Any]] = {}


class GraphData(BaseModel):
    nodes: List[GraphNode]
    edges: List[GraphEdge]
    clusters: List[Dict[str, Any]]
    suspicious_patterns: List[Dict[str, Any]]


class DashboardStats(BaseModel):
    total_events: int
    total_anomalies: int
    suspicious_users: int
    active_alerts: int
    threat_level: str
    anomaly_rate: float
    top_attack_types: List[Dict[str, Any]]
    timeline: List[Dict[str, Any]]
    severity_distribution: Dict[str, int]


class TimelinePoint(BaseModel):
    timestamp: str
    count: int
    anomalies: int
    risk_avg: float
