"""
Classification using Random Forest and SVM for threat classification.
"""
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import logging

logger = logging.getLogger(__name__)


class ThreatClassifier:
    """
    Multi-model threat classifier using Random Forest and SVM.
    
    Random Forest: Primary classifier for risk prediction
    SVM: Secondary classifier for pattern recognition
    """

    def __init__(self):
        self.rf_model = RandomForestClassifier(
            n_estimators=150,
            max_depth=20,
            min_samples_split=5,
            random_state=42,
            n_jobs=-1,
            class_weight="balanced"
        )
        self.svm_model = SVC(
            kernel="rbf",
            probability=True,
            random_state=42,
            class_weight="balanced",
            C=1.0,
            gamma="scale"
        )
        self._rf_fitted = False
        self._svm_fitted = False

    def fit(self, X: np.ndarray, y: np.ndarray) -> dict:
        """Train both classifiers and return evaluation metrics."""
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )

        # ── Random Forest ───────────────────────────────────────
        logger.info("Training Random Forest classifier...")
        self.rf_model.fit(X_train, y_train)
        self._rf_fitted = True
        rf_pred = self.rf_model.predict(X_test)
        rf_report = classification_report(y_test, rf_pred, output_dict=True, zero_division=0)

        # ── SVM ─────────────────────────────────────────────────
        # Use subset for SVM (faster training)
        max_svm = min(5000, len(X_train))
        logger.info(f"Training SVM classifier on {max_svm} samples...")
        self.svm_model.fit(X_train[:max_svm], y_train[:max_svm])
        self._svm_fitted = True
        svm_pred = self.svm_model.predict(X_test)
        svm_report = classification_report(y_test, svm_pred, output_dict=True, zero_division=0)

        # ── Feature Importance (RF) ─────────────────────────────
        importances = self.rf_model.feature_importances_

        return {
            "random_forest": {
                "accuracy": rf_report.get("accuracy", 0),
                "precision": rf_report.get("weighted avg", {}).get("precision", 0),
                "recall": rf_report.get("weighted avg", {}).get("recall", 0),
                "f1_score": rf_report.get("weighted avg", {}).get("f1-score", 0),
            },
            "svm": {
                "accuracy": svm_report.get("accuracy", 0),
                "precision": svm_report.get("weighted avg", {}).get("precision", 0),
                "recall": svm_report.get("weighted avg", {}).get("recall", 0),
                "f1_score": svm_report.get("weighted avg", {}).get("f1-score", 0),
            },
            "feature_importance": importances.tolist(),
        }

    def predict_risk(self, X: np.ndarray) -> np.ndarray:
        """Predict risk probability using Random Forest."""
        if not self._rf_fitted:
            raise RuntimeError("RF model not fitted.")
        return self.rf_model.predict_proba(X)[:, 1]

    def predict_svm(self, X: np.ndarray) -> np.ndarray:
        """Predict using SVM."""
        if not self._svm_fitted:
            raise RuntimeError("SVM model not fitted.")
        return self.svm_model.predict_proba(X)[:, 1]

    def ensemble_predict(self, X: np.ndarray) -> np.ndarray:
        """Ensemble prediction combining RF and SVM scores."""
        rf_scores = self.predict_risk(X)
        svm_scores = self.predict_svm(X)
        # Weighted average: RF 60%, SVM 40%
        return 0.6 * rf_scores + 0.4 * svm_scores
