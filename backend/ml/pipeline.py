"""
ML Pipeline — orchestrates all ML models and produces final analysis results.
"""
import numpy as np
import pandas as pd
from typing import Dict, Any, Tuple
import logging

from ml.anomaly_detection import AnomalyDetector
from ml.classification import ThreatClassifier
from ml.clustering import ThreatClusterer

logger = logging.getLogger(__name__)


class MLPipeline:
    """
    Unified ML pipeline that runs all models and computes the
    Correlation Confidence Score (CCS).
    
    CCS = (w1 × similarity) + (w2 × temporal) + (w3 × behavioral)
    """

    def __init__(self):
        self.anomaly_detector = AnomalyDetector(contamination=0.08, n_estimators=200)
        self.classifier = ThreatClassifier()
        self.clusterer = ThreatClusterer(eps=0.8, min_samples=5)

    def run(self, df: pd.DataFrame, X: np.ndarray) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Execute the full ML pipeline."""
        results = {}

        # ── 1. Anomaly Detection (Isolation Forest) ────────────
        logger.info("Running anomaly detection...")
        self.anomaly_detector.fit(X)
        df["anomaly_flag"] = self.anomaly_detector.predict(X)
        df["anomaly_score"] = self.anomaly_detector.score_samples(X)
        results["anomaly_detection"] = {
            "total_anomalies": int(df["anomaly_flag"].sum()),
            "anomaly_rate": round(df["anomaly_flag"].mean() * 100, 2),
        }

        # ── 2. Classification (Random Forest + SVM) ────────────
        logger.info("Running threat classification...")
        y = (df["risk_score_label"] > 0.5).astype(int)
        eval_metrics = self.classifier.fit(X, y)
        df["risk_score"] = self.classifier.predict_risk(X) * 100
        df["svm_score"] = self.classifier.predict_svm(X) * 100
        df["ensemble_score"] = self.classifier.ensemble_predict(X) * 100
        results["classification"] = eval_metrics

        # ── 3. Clustering (DBSCAN) ─────────────────────────────
        logger.info("Running threat clustering...")
        df["cluster_id"] = self.clusterer.fit_predict(X)
        cluster_summary = self.clusterer.get_cluster_summary(df["cluster_id"].values, df)
        results["clustering"] = {
            "num_clusters": len(cluster_summary),
            "clusters": cluster_summary,
        }

        # ── 4. Severity Classification ─────────────────────────
        df["severity"] = pd.cut(
            df["ensemble_score"],
            bins=[0, 25, 50, 75, 100],
            labels=["low", "medium", "high", "critical"],
            include_lowest=True
        ).astype(str)

        # ── 5. Correlation Confidence Score ─────────────────────
        ccs = self._compute_ccs(df)
        results["correlation_confidence_score"] = round(ccs, 4)

        # ── Summary Stats ──────────────────────────────────────
        results["summary"] = {
            "total_analyzed": len(df),
            "anomalies_detected": int(df["anomaly_flag"].sum()),
            "high_risk_count": int((df["ensemble_score"] > 70).sum()),
            "critical_count": int((df["severity"] == "critical").sum()),
            "suspicious_users": df[df["ensemble_score"] > 60]["user_id"].unique().tolist(),
        }

        logger.info(f"ML Pipeline complete. CCS={ccs:.4f}, Anomalies={results['summary']['anomalies_detected']}")
        return df, results

    def _compute_ccs(self, df: pd.DataFrame) -> float:
        """
        Compute Correlation Confidence Score.
        CCS = (w1 × similarity) + (w2 × temporal) + (w3 × behavioral)
        """
        w1, w2, w3 = 0.4, 0.3, 0.3

        # Similarity component: how well anomaly scores cluster
        anomaly_scores = df["anomaly_score"].values
        similarity = np.std(anomaly_scores)  # Higher std = better separation
        similarity_norm = min(similarity / 0.3, 1.0)  # Normalize

        # Temporal component: are anomalies temporally correlated?
        if "hour" in df.columns:
            anomaly_hours = df[df["anomaly_flag"] == 1]["hour"]
            if len(anomaly_hours) > 1:
                temporal = 1 - (anomaly_hours.std() / 12)  # Normalized
                temporal = max(0, min(temporal, 1))
            else:
                temporal = 0
        else:
            temporal = 0

        # Behavioral component: do suspicious users show repeated patterns?
        if "user_id" in df.columns and "anomaly_flag" in df.columns:
            user_anomaly_rate = df.groupby("user_id")["anomaly_flag"].mean()
            repeat_offenders = (user_anomaly_rate > 0.2).sum()
            behavioral = min(repeat_offenders / 5, 1.0)
        else:
            behavioral = 0

        ccs = (w1 * similarity_norm) + (w2 * temporal) + (w3 * behavioral)
        return float(ccs)
