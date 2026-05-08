"""
Data preprocessor — cleaning, feature engineering, and transformation pipeline.
"""
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler
from typing import Tuple, Dict, Any
import logging

logger = logging.getLogger(__name__)


class ForensicPreprocessor:
    """
    End-to-end data preprocessing pipeline for forensic log data.
    
    Pipeline stages:
    1. Data cleaning (missing values, duplicates, type casting)
    2. Feature engineering (temporal, behavioral, network features)
    3. Encoding (categorical → numerical)
    4. Scaling (standardization)
    """

    def __init__(self):
        self.encoders: Dict[str, LabelEncoder] = {}
        self.scaler = StandardScaler()
        self.feature_columns = []
        self._fitted = False

    def clean(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Stage 1: Data cleaning."""
        original_count = len(df)
        summary = {"original_records": original_count}

        # Drop duplicates
        df = df.drop_duplicates(subset=["log_id"], keep="first")
        summary["duplicates_removed"] = original_count - len(df)

        # Handle missing values
        missing_before = df.isnull().sum().sum()
        df["user_id"] = df["user_id"].fillna("unknown")
        df["ip_address"] = df["ip_address"].fillna("0.0.0.0")
        df["activity_type"] = df["activity_type"].fillna("UNKNOWN")
        df["status"] = df["status"].fillna("UNKNOWN")
        df["bytes_sent"] = df["bytes_sent"].fillna(0)
        df["bytes_received"] = df["bytes_received"].fillna(0)
        df["duration"] = df["duration"].fillna(0)
        df["dest_port"] = df["dest_port"].fillna(0)
        df["src_port"] = df["src_port"].fillna(0)
        df["protocol"] = df["protocol"].fillna("UNKNOWN")
        df["device_id"] = df["device_id"].fillna("unknown")
        df["geo_location"] = df["geo_location"].fillna("Unknown")
        # Handle new fields gracefully
        if "crime_type" in df.columns:
            df["crime_type"] = df["crime_type"].fillna("none")
        if "device_type" in df.columns:
            df["device_type"] = df["device_type"].fillna("unknown")
        if "location_city" in df.columns:
            df["location_city"] = df["location_city"].fillna("Unknown")
        if "location_country" in df.columns:
            df["location_country"] = df["location_country"].fillna("Unknown")
        summary["missing_values_filled"] = int(missing_before)

        # Parse timestamps
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
        invalid_ts = df["timestamp"].isnull().sum()
        if invalid_ts > 0:
            df = df.dropna(subset=["timestamp"])
            summary["invalid_timestamps_dropped"] = int(invalid_ts)

        summary["clean_records"] = len(df)
        logger.info(f"Cleaning complete: {summary}")
        return df, summary

    def engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Stage 2: Feature engineering."""
        # ── Temporal Features ───────────────────────────────────
        df["hour"] = df["timestamp"].dt.hour
        df["day_of_week"] = df["timestamp"].dt.dayofweek
        df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)
        df["is_night"] = ((df["hour"] >= 22) | (df["hour"] <= 5)).astype(int)

        # ── Network Features ───────────────────────────────────
        df["bytes_ratio"] = np.where(
            df["bytes_received"] > 0,
            df["bytes_sent"] / (df["bytes_received"] + 1),
            df["bytes_sent"]
        )
        df["is_high_port"] = (df["dest_port"] > 1024).astype(int)
        df["is_suspicious_port"] = df["dest_port"].isin([4444, 8888, 9999, 1337, 31337]).astype(int)

        # ── Behavioral Features (per user) ──────────────────────
        user_stats = df.groupby("user_id").agg(
            event_count=("log_id", "count"),
            unique_ips=("ip_address", "nunique"),
            fail_count=("status", lambda x: (x == "FAILED").sum()),
            unique_activities=("activity_type", "nunique"),
            avg_bytes_sent=("bytes_sent", "mean"),
        ).reset_index()

        user_stats["fail_rate"] = user_stats["fail_count"] / (user_stats["event_count"] + 1)
        user_stats["ip_diversity"] = user_stats["unique_ips"] / (user_stats["event_count"] + 1)

        df = df.merge(
            user_stats[["user_id", "event_count", "fail_rate", "ip_diversity", "avg_bytes_sent"]],
            on="user_id", how="left"
        )

        logger.info(f"Feature engineering complete: {len(df.columns)} columns")
        return df

    def encode_and_scale(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, np.ndarray]:
        """Stage 3 & 4: Encoding and scaling."""
        categorical_cols = ["user_id", "ip_address", "activity_type", "status",
                           "protocol", "device_id", "geo_location"]

        for col in categorical_cols:
            if col in df.columns:
                le = LabelEncoder()
                df[f"{col}_encoded"] = le.fit_transform(df[col].astype(str))
                self.encoders[col] = le

        self.feature_columns = [
            "user_id_encoded", "ip_address_encoded", "activity_type_encoded",
            "status_encoded", "protocol_encoded", "device_id_encoded",
            "geo_location_encoded", "hour", "day_of_week", "is_weekend",
            "is_night", "bytes_sent", "bytes_received", "duration",
            "bytes_ratio", "is_high_port", "is_suspicious_port",
            "src_port", "dest_port", "event_count", "fail_rate",
            "ip_diversity", "avg_bytes_sent"
        ]

        available_features = [c for c in self.feature_columns if c in df.columns]
        X = df[available_features].fillna(0).values
        X_scaled = self.scaler.fit_transform(X)
        self._fitted = True

        logger.info(f"Encoding & scaling complete: {X_scaled.shape[1]} features")
        return df, X_scaled

    def run_pipeline(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, np.ndarray, Dict[str, Any]]:
        """Execute the full preprocessing pipeline."""
        df, cleaning_summary = self.clean(df)
        df = self.engineer_features(df)
        df, X_scaled = self.encode_and_scale(df)

        summary = {
            **cleaning_summary,
            "features_extracted": X_scaled.shape[1],
            "feature_names": [c for c in self.feature_columns if c in df.columns],
        }
        return df, X_scaled, summary
