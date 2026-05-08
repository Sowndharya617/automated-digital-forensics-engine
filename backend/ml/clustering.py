"""
DBSCAN clustering for identifying attack clusters and behavioral groups.
"""
import numpy as np
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler
from collections import Counter
import logging

logger = logging.getLogger(__name__)


class ThreatClusterer:
    """
    DBSCAN-based threat clustering engine.
    
    Identifies groups of related suspicious activities without
    requiring a predefined number of clusters. Density-based
    approach naturally separates attack campaigns from noise.
    """

    def __init__(self, eps: float = 0.5, min_samples: int = 5):
        self.model = DBSCAN(
            eps=eps,
            min_samples=min_samples,
            metric="euclidean",
            n_jobs=-1
        )
        self._fitted = False

    def fit_predict(self, X: np.ndarray) -> np.ndarray:
        """
        Cluster the data and return cluster labels.
        -1 indicates noise/outlier points.
        """
        logger.info(f"Running DBSCAN clustering on {X.shape[0]} samples...")

        # Scale features for distance-based clustering
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)

        labels = self.model.fit_predict(X_scaled)
        self._fitted = True

        n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
        n_noise = (labels == -1).sum()
        logger.info(f"DBSCAN found {n_clusters} clusters, {n_noise} noise points")

        return labels

    def get_cluster_summary(self, labels: np.ndarray, df=None) -> list:
        """Summarize each cluster."""
        clusters = []
        unique_labels = sorted(set(labels))

        for label in unique_labels:
            if label == -1:
                continue
            mask = labels == label
            cluster_info = {
                "cluster_id": int(label),
                "size": int(mask.sum()),
                "percentage": round(mask.sum() / len(labels) * 100, 2),
            }

            if df is not None and len(df) == len(labels):
                cluster_df = df[mask]
                if "user_id" in cluster_df.columns:
                    cluster_info["top_users"] = cluster_df["user_id"].value_counts().head(3).to_dict()
                if "activity_type" in cluster_df.columns:
                    cluster_info["top_activities"] = cluster_df["activity_type"].value_counts().head(3).to_dict()
                if "ip_address" in cluster_df.columns:
                    cluster_info["unique_ips"] = int(cluster_df["ip_address"].nunique())
                if "risk_score_label" in cluster_df.columns:
                    cluster_info["avg_risk"] = round(float(cluster_df["risk_score_label"].mean()), 3)

            clusters.append(cluster_info)

        # Sort by average risk descending
        clusters.sort(key=lambda c: c.get("avg_risk", 0), reverse=True)
        return clusters
