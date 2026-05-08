"""
Anomaly detection using Isolation Forest.
"""
import numpy as np
from sklearn.ensemble import IsolationForest
import logging

logger = logging.getLogger(__name__)


class AnomalyDetector:
    """
    Isolation Forest-based anomaly detector for forensic log data.
    
    Detects outliers in high-dimensional feature space by isolating
    observations through random feature splits. Points requiring
    fewer splits to isolate are more likely anomalies.
    """

    def __init__(self, contamination: float = 0.08, n_estimators: int = 200):
        self.model = IsolationForest(
            contamination=contamination,
            n_estimators=n_estimators,
            max_samples="auto",
            random_state=42,
            n_jobs=-1
        )
        self._fitted = False

    def fit(self, X: np.ndarray) -> "AnomalyDetector":
        """Train the Isolation Forest model."""
        logger.info(f"Training Isolation Forest on {X.shape[0]} samples, {X.shape[1]} features")
        self.model.fit(X)
        self._fitted = True
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Predict anomalies.
        Returns: array of 0 (normal) and 1 (anomaly)
        """
        if not self._fitted:
            raise RuntimeError("Model not fitted. Call fit() first.")
        raw = self.model.predict(X)
        # Convert: -1 (anomaly) → 1, 1 (normal) → 0
        return (raw == -1).astype(int)

    def score_samples(self, X: np.ndarray) -> np.ndarray:
        """
        Return anomaly scores for each sample.
        Lower (more negative) = more anomalous.
        Normalized to [0, 1] where 1 = most anomalous.
        """
        if not self._fitted:
            raise RuntimeError("Model not fitted. Call fit() first.")
        raw_scores = self.model.score_samples(X)
        # Normalize to [0, 1]
        min_s, max_s = raw_scores.min(), raw_scores.max()
        if max_s - min_s == 0:
            return np.zeros(len(raw_scores))
        normalized = 1 - (raw_scores - min_s) / (max_s - min_s)
        return normalized
