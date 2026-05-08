"""
Service layer — business logic for data processing and analysis.
Orchestrates data pipeline, ML engine, and graph engine.
"""
import pandas as pd
import numpy as np
import io
import os
import uuid
import logging
from typing import Dict, Any, Tuple, Optional

from data.generator import generate_forensic_dataset, save_dataset
from data.preprocessor import ForensicPreprocessor
from data.profiler import generate_criminal_profiles
from data.alert_generator import generate_human_alerts
from ml.pipeline import MLPipeline
from graph.engine import GraphEngine
from graph.correlation import CorrelationEngine

logger = logging.getLogger(__name__)


class ForensicService:
    """
    Main service orchestrating the full forensic analysis pipeline.
    
    Pipeline:
    1. Data Ingestion → upload / generate
    2. Preprocessing → clean, feature engineer, encode
    3. ML Analysis → anomaly detection, classification, clustering
    4. Graph Correlation → build entity graph, detect patterns
    5. Criminal Profiling → generate profiles with explanations
    6. Human Alerts → readable alert generation
    7. Explainable Correlations → why entities are connected
    8. Scoring → CCS computation
    9. Results → formatted for frontend
    """

    def __init__(self):
        self.datasets: Dict[str, pd.DataFrame] = {}
        self.processed: Dict[str, Dict[str, Any]] = {}
        self.profiles: Dict[str, list] = {}
        self.human_alerts: Dict[str, list] = {}
        self.correlation_cases: Dict[str, list] = {}
        self.preprocessor = ForensicPreprocessor()
        self.ml_pipeline = MLPipeline()
        self.graph_engine = GraphEngine()
        self.correlation_engine = CorrelationEngine()

    # ── 1. Data Ingestion ───────────────────────────────────────
    async def upload_dataset(self, file_content: bytes, filename: str) -> Dict[str, Any]:
        """Ingest a CSV file and return summary."""
        dataset_id = str(uuid.uuid4())[:8]

        try:
            df = pd.read_csv(io.StringIO(file_content.decode("utf-8")))
        except Exception as e:
            raise ValueError(f"Failed to parse CSV: {str(e)}")

        self.datasets[dataset_id] = df
        logger.info(f"Dataset {dataset_id} uploaded: {len(df)} records, {len(df.columns)} columns")

        return {
            "status": "success",
            "dataset_id": dataset_id,
            "filename": filename,
            "total_records": len(df),
            "columns": df.columns.tolist(),
            "preview": df.head(5).fillna("").to_dict(orient="records"),
        }

    def generate_demo_dataset(self, num_records: int = 10000) -> Dict[str, Any]:
        """Generate and load a demo dataset."""
        dataset_id = "demo_" + str(uuid.uuid4())[:4]
        df = generate_forensic_dataset(num_records)
        self.datasets[dataset_id] = df

        # Also save to disk
        save_path = os.path.join(os.path.dirname(__file__), "..", "datasets", "forensic_logs.csv")
        save_dataset(df, save_path)

        logger.info(f"Demo dataset generated: {len(df)} records")
        return {
            "status": "success",
            "dataset_id": dataset_id,
            "filename": "forensic_logs.csv (generated)",
            "total_records": len(df),
            "columns": df.columns.tolist(),
            "preview": df.head(5).fillna("").to_dict(orient="records"),
        }

    # ── 2. Preprocessing ───────────────────────────────────────
    def preprocess(self, dataset_id: str) -> Dict[str, Any]:
        """Run the preprocessing pipeline."""
        if dataset_id not in self.datasets:
            raise KeyError(f"Dataset {dataset_id} not found")

        df = self.datasets[dataset_id].copy()
        df, X_scaled, summary = self.preprocessor.run_pipeline(df)

        self.datasets[dataset_id] = df
        self.processed[dataset_id] = {
            "X_scaled": X_scaled,
            "summary": summary,
        }

        logger.info(f"Preprocessing complete for {dataset_id}: {X_scaled.shape}")
        return {
            "status": "success",
            "dataset_id": dataset_id,
            "records_processed": len(df),
            "features_extracted": X_scaled.shape[1],
            "cleaning_summary": summary,
        }

    # ── 3. Full Analysis ───────────────────────────────────────
    def analyze(self, dataset_id: str) -> Dict[str, Any]:
        """Run the complete analysis pipeline (preprocess + ML + graph + profiles + alerts)."""
        if dataset_id not in self.datasets:
            raise KeyError(f"Dataset {dataset_id} not found")

        df = self.datasets[dataset_id].copy()

        # Auto-preprocess if not done
        if dataset_id not in self.processed:
            df, X_scaled, _ = self.preprocessor.run_pipeline(df)
        else:
            X_scaled = self.processed[dataset_id]["X_scaled"]

        # ── ML Pipeline ────────────────────────────────────────
        df, ml_results = self.ml_pipeline.run(df, X_scaled)

        # ── Graph Correlation ──────────────────────────────────
        self.graph_engine.build_graph(df)
        suspicious_clusters = self.graph_engine.detect_suspicious_clusters(min_risk=25)
        attack_patterns = self.graph_engine.find_attack_patterns()
        graph_data = self.graph_engine.to_serializable()

        # ── Temporal Correlation ───────────────────────────────
        temporal = self.correlation_engine.compute_temporal_correlation(df)
        user_profiles = self.correlation_engine.compute_user_behavior_profiles(df)
        attack_dist = self.correlation_engine.compute_attack_type_distribution(df)

        # ── Explainable Correlations ───────────────────────────
        try:
            correlation_cases = self.correlation_engine.compute_explainable_correlations(df, graph_data)
            self.correlation_cases[dataset_id] = correlation_cases
        except Exception as e:
            logger.warning(f"Explainable correlation failed: {e}")
            correlation_cases = []

        # ── Criminal Profiles ──────────────────────────────────
        try:
            profiles = generate_criminal_profiles(df)
            self.profiles[dataset_id] = profiles
        except Exception as e:
            logger.warning(f"Profile generation failed: {e}")
            profiles = []

        # ── Human-Readable Alerts ──────────────────────────────
        try:
            human_alerts = generate_human_alerts(df)
            self.human_alerts[dataset_id] = human_alerts
        except Exception as e:
            logger.warning(f"Human alert generation failed: {e}")
            human_alerts = []

        # ── Build Legacy Alerts (keep existing) ────────────────
        alerts_df = df[df["ensemble_score"] > 50].sort_values("ensemble_score", ascending=False)
        alerts = []
        for _, row in alerts_df.head(50).iterrows():
            alerts.append({
                "id": str(row.get("log_id", "")),
                "timestamp": str(row.get("timestamp", "")),
                "user_id": str(row.get("user_id", "")),
                "ip_address": str(row.get("ip_address", "")),
                "activity_type": str(row.get("activity_type", "")),
                "status": str(row.get("status", "")),
                "risk_score": round(float(row.get("ensemble_score", 0)), 2),
                "anomaly_flag": int(row.get("anomaly_flag", 0)),
                "severity": str(row.get("severity", "low")),
                "cluster_id": int(row.get("cluster_id", -1)) if pd.notna(row.get("cluster_id")) else None,
            })

        # Update stored dataset
        self.datasets[dataset_id] = df

        # ── Dashboard-friendly insights ────────────────────────
        high_risk_profiles = [p for p in profiles if p["risk_level"] == "High"]
        medium_risk_profiles = [p for p in profiles if p["risk_level"] == "Medium"]

        insights = {
            "suspicious_activities_detected": ml_results["summary"]["anomalies_detected"],
            "high_risk_individuals": len(high_risk_profiles),
            "medium_risk_individuals": len(medium_risk_profiles),
            "active_threat_cases": len([c for c in correlation_cases if c.get("risk_level") == "High"]),
            "critical_alerts": len([a for a in human_alerts if a.get("severity") == "critical"]),
            "total_profiles_generated": len(profiles),
        }

        # ── Final Response ─────────────────────────────────────
        return {
            "status": "success",
            "dataset_id": dataset_id,
            "total_analyzed": ml_results["summary"]["total_analyzed"],
            "anomalies_detected": ml_results["summary"]["anomalies_detected"],
            "high_risk_count": ml_results["summary"]["high_risk_count"],
            "suspicious_users": ml_results["summary"]["suspicious_users"],
            "correlation_score": ml_results["correlation_confidence_score"],
            "model_results": {
                "anomaly_detection": ml_results["anomaly_detection"],
                "classification": ml_results["classification"],
                "clustering": ml_results["clustering"],
            },
            "alerts": alerts,
            "human_alerts": human_alerts,
            "profiles": profiles,
            "correlation_cases": correlation_cases,
            "insights": insights,
            "graph": {
                **graph_data,
                "clusters": suspicious_clusters,
                "suspicious_patterns": attack_patterns,
            },
            "temporal_analysis": temporal,
            "user_profiles": user_profiles[:20],
            "attack_distribution": attack_dist,
        }

    # ── Dashboard Stats ────────────────────────────────────────
    def get_dashboard_stats(self, dataset_id: str) -> Dict[str, Any]:
        """Get dashboard statistics."""
        if dataset_id not in self.datasets:
            raise KeyError(f"Dataset {dataset_id} not found")

        df = self.datasets[dataset_id]
        risk_col = "ensemble_score" if "ensemble_score" in df.columns else "risk_score_label"

        total = len(df)
        anomalies = int(df.get("anomaly_flag", pd.Series([0] * total)).sum())
        suspicious = df[df.get(risk_col, pd.Series([0] * total)) > 50]["user_id"].nunique() if risk_col in df.columns else 0
        critical = int((df.get("severity", pd.Series(["low"] * total)) == "critical").sum()) if "severity" in df.columns else 0
        anomaly_rate = round(anomalies / total * 100, 2) if total > 0 else 0

        # Threat level
        if anomaly_rate > 15:
            threat_level = "critical"
        elif anomaly_rate > 10:
            threat_level = "high"
        elif anomaly_rate > 5:
            threat_level = "medium"
        else:
            threat_level = "low"

        # Top attack types
        if "activity_type" in df.columns:
            top_attacks = df["activity_type"].value_counts().head(5).reset_index()
            top_attacks.columns = ["type", "count"]
            top_attacks = top_attacks.to_dict(orient="records")
        else:
            top_attacks = []

        # Severity distribution
        if "severity" in df.columns:
            sev_dist = df["severity"].value_counts().to_dict()
        else:
            sev_dist = {"low": total, "medium": 0, "high": 0, "critical": 0}

        # Timeline
        if "timestamp" in df.columns:
            df_t = df.copy()
            df_t["timestamp"] = pd.to_datetime(df_t["timestamp"])
            df_t["date"] = df_t["timestamp"].dt.date.astype(str)
            timeline = df_t.groupby("date").agg(
                count=("log_id", "count"),
                anomalies=("anomaly_flag", "sum") if "anomaly_flag" in df_t.columns else ("log_id", "count"),
                risk_avg=(risk_col, "mean") if risk_col in df_t.columns else ("log_id", "count"),
            ).reset_index()
            timeline_data = timeline.to_dict(orient="records")
        else:
            timeline_data = []

        return {
            "total_events": total,
            "total_anomalies": anomalies,
            "suspicious_users": suspicious,
            "active_alerts": critical,
            "threat_level": threat_level,
            "anomaly_rate": anomaly_rate,
            "top_attack_types": top_attacks,
            "timeline": timeline_data,
            "severity_distribution": sev_dist,
        }

    # ── Profiles Endpoint ──────────────────────────────────────
    def get_profiles(self, dataset_id: str) -> Dict[str, Any]:
        """Get criminal profiles for a dataset."""
        if dataset_id not in self.datasets:
            raise KeyError(f"Dataset {dataset_id} not found")

        profiles = self.profiles.get(dataset_id, [])
        if not profiles:
            # Generate on-demand if not cached
            try:
                profiles = generate_criminal_profiles(self.datasets[dataset_id])
                self.profiles[dataset_id] = profiles
            except Exception as e:
                logger.warning(f"Profile generation failed: {e}")
                profiles = []

        return {
            "status": "success",
            "dataset_id": dataset_id,
            "total_profiles": len(profiles),
            "profiles": profiles,
        }

    # ── Human Alerts Endpoint ──────────────────────────────────
    def get_human_alerts(self, dataset_id: str) -> Dict[str, Any]:
        """Get human-readable alerts for a dataset."""
        if dataset_id not in self.datasets:
            raise KeyError(f"Dataset {dataset_id} not found")

        alerts = self.human_alerts.get(dataset_id, [])
        if not alerts:
            try:
                alerts = generate_human_alerts(self.datasets[dataset_id])
                self.human_alerts[dataset_id] = alerts
            except Exception as e:
                logger.warning(f"Alert generation failed: {e}")
                alerts = []

        return {
            "status": "success",
            "dataset_id": dataset_id,
            "total_alerts": len(alerts),
            "alerts": alerts,
        }

    # ── Correlation Cases Endpoint ─────────────────────────────
    def get_correlation_cases(self, dataset_id: str) -> Dict[str, Any]:
        """Get explainable correlation cases for a dataset."""
        if dataset_id not in self.datasets:
            raise KeyError(f"Dataset {dataset_id} not found")

        cases = self.correlation_cases.get(dataset_id, [])
        return {
            "status": "success",
            "dataset_id": dataset_id,
            "total_cases": len(cases),
            "cases": cases,
        }
