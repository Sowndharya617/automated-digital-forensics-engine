"""
Correlation analysis between historical and current forensic data.
Enhanced with explainable correlation reasons.
"""
import numpy as np
import pandas as pd
from typing import Dict, Any, List
import logging
import uuid

logger = logging.getLogger(__name__)


class CorrelationEngine:
    """
    Cross-temporal correlation engine.
    Correlates historical patterns with current forensic data
    to identify recurring attack campaigns and evolving threats.
    
    Enhanced with explainable correlation output that returns
    human-readable reasons for entity connections.
    """

    @staticmethod
    def compute_temporal_correlation(df: pd.DataFrame) -> Dict[str, Any]:
        """
        Analyze temporal patterns in forensic data.
        Returns hourly and daily activity distributions with anomaly overlay.
        """
        df_copy = df.copy()
        df_copy["timestamp"] = pd.to_datetime(df_copy["timestamp"])
        df_copy["hour"] = df_copy["timestamp"].dt.hour
        df_copy["date"] = df_copy["timestamp"].dt.date.astype(str)

        # Hourly distribution
        hourly = df_copy.groupby("hour").agg(
            total=("log_id", "count"),
            anomalies=("anomaly_flag", "sum") if "anomaly_flag" in df_copy.columns else ("log_id", "count"),
        ).reset_index()

        if "anomaly_flag" not in df_copy.columns:
            hourly["anomalies"] = 0

        hourly_data = hourly.to_dict(orient="records")

        # Daily timeline
        daily = df_copy.groupby("date").agg(
            total=("log_id", "count"),
            anomalies=("anomaly_flag", "sum") if "anomaly_flag" in df_copy.columns else ("log_id", "count"),
            avg_risk=("ensemble_score", "mean") if "ensemble_score" in df_copy.columns else ("risk_score_label", "mean"),
        ).reset_index()

        if "anomaly_flag" not in df_copy.columns:
            daily["anomalies"] = 0

        daily_data = daily.to_dict(orient="records")

        return {
            "hourly_distribution": hourly_data,
            "daily_timeline": daily_data,
        }

    @staticmethod
    def compute_user_behavior_profiles(df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Build behavioral profiles for each user."""
        profiles = []

        for user in df["user_id"].unique():
            user_df = df[df["user_id"] == user]

            profile = {
                "user_id": user,
                "total_events": len(user_df),
                "unique_ips": int(user_df["ip_address"].nunique()),
                "activity_distribution": user_df["activity_type"].value_counts().to_dict(),
                "status_distribution": user_df["status"].value_counts().to_dict(),
                "avg_risk": round(float(user_df.get("ensemble_score", user_df.get("risk_score_label", pd.Series([0]))).mean()), 2),
                "anomaly_count": int(user_df.get("anomaly_flag", pd.Series([0])).sum()),
                "is_suspicious": bool(
                    user_df.get("ensemble_score", user_df.get("risk_score_label", pd.Series([0]))).mean() > 50
                ),
            }

            if "hour" in user_df.columns:
                profile["peak_hours"] = user_df["hour"].value_counts().head(3).to_dict()
            if "geo_location" in user_df.columns:
                profile["locations"] = user_df["geo_location"].value_counts().to_dict()

            profiles.append(profile)

        profiles.sort(key=lambda p: p["avg_risk"], reverse=True)
        return profiles

    @staticmethod
    def compute_attack_type_distribution(df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Compute distribution of attack types."""
        dist = df["activity_type"].value_counts().reset_index()
        dist.columns = ["activity_type", "count"]
        
        result = []
        for _, row in dist.iterrows():
            activity_df = df[df["activity_type"] == row["activity_type"]]
            avg_risk = float(activity_df.get("ensemble_score", activity_df.get("risk_score_label", pd.Series([0]))).mean())
            result.append({
                "activity_type": row["activity_type"],
                "count": int(row["count"]),
                "percentage": round(int(row["count"]) / len(df) * 100, 2),
                "avg_risk": round(avg_risk, 2),
            })
        
        return result

    @staticmethod
    def compute_explainable_correlations(df: pd.DataFrame, graph_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generate explainable correlation cases.
        
        Instead of just CCS scores, returns structured objects with:
        - case_id
        - connected_entities
        - correlation_reasons (human-readable)
        - confidence_score
        """
        risk_col = "ensemble_score" if "ensemble_score" in df.columns else "risk_score_label"
        cases = []

        # ── 1. IP-based correlations ───────────────────────────
        try:
            ip_user_groups = df.groupby("ip_address")["user_id"].apply(lambda x: list(x.unique())).reset_index()
            for _, row in ip_user_groups.iterrows():
                users_on_ip = row["user_id"]
                if len(users_on_ip) < 2:
                    continue

                ip = row["ip_address"]
                ip_data = df[df["ip_address"] == ip]
                avg_risk = float(ip_data[risk_col].mean()) if risk_col in ip_data.columns else 0

                if avg_risk < 20:
                    continue

                reasons = [f"Same IP address ({ip})"]

                # Check timestamp proximity
                if "timestamp" in ip_data.columns:
                    ts = pd.to_datetime(ip_data["timestamp"])
                    time_range = (ts.max() - ts.min()).total_seconds() / 3600
                    if time_range < 1:
                        reasons.append("Activities within 1-hour window")
                    elif time_range < 24:
                        reasons.append("Activities within same day")

                # Check attack type similarity
                if "activity_type" in ip_data.columns:
                    activities = ip_data["activity_type"].unique()
                    suspicious = [a for a in activities if a in
                                  ["DATA_EXFILTRATION", "C2_COMMUNICATION", "LATERAL_MOVEMENT",
                                   "PRIVILEGE_ESCALATION", "PORT_SCAN", "EXECUTE_SCRIPT", "FAILED_LOGIN"]]
                    if len(suspicious) > 0:
                        reasons.append(f"Same attack type: {', '.join(suspicious[:3])}")

                # Crime type match
                if "crime_type" in ip_data.columns:
                    crimes = ip_data[ip_data["crime_type"] != "none"]["crime_type"].unique()
                    if len(crimes) > 0:
                        reasons.append(f"Linked crime types: {', '.join(crimes[:3])}")

                confidence = min(avg_risk / 100, 1.0)

                cases.append({
                    "case_id": f"CASE-IP-{str(uuid.uuid5(uuid.NAMESPACE_DNS, ip))[:8].upper()}",
                    "correlation_type": "ip_match",
                    "connected_entities": users_on_ip[:6],
                    "pivot_entity": ip,
                    "correlation_reasons": reasons,
                    "confidence_score": round(confidence, 4),
                    "event_count": len(ip_data),
                    "risk_level": "High" if avg_risk > 60 else "Medium" if avg_risk > 30 else "Low",
                })
        except Exception as e:
            logger.warning(f"IP correlation failed: {e}")

        # ── 2. Temporal pattern correlations ────────────────────
        try:
            if "hour" in df.columns and "anomaly_flag" in df.columns:
                anomalous = df[df["anomaly_flag"] == 1]
                if len(anomalous) > 0:
                    hour_groups = anomalous.groupby("hour")["user_id"].apply(lambda x: list(x.unique())).reset_index()
                    for _, row in hour_groups.iterrows():
                        users_in_hour = row["user_id"]
                        if len(users_in_hour) < 2:
                            continue

                        hour = int(row["hour"])
                        hour_data = anomalous[anomalous["hour"] == hour]
                        avg_risk = float(hour_data[risk_col].mean()) if risk_col in hour_data.columns else 0

                        if avg_risk < 30:
                            continue

                        reasons = [
                            f"Similar timestamp pattern (hour {hour}:00)",
                            f"Multiple anomalous users active simultaneously",
                        ]

                        if "activity_type" in hour_data.columns:
                            top_activity = hour_data["activity_type"].mode()
                            if len(top_activity) > 0:
                                reasons.append(f"Common activity: {top_activity.iloc[0]}")

                        confidence = min(avg_risk / 100 * 0.8, 1.0)

                        cases.append({
                            "case_id": f"CASE-TMP-{hour:02d}{str(uuid.uuid4())[:4].upper()}",
                            "correlation_type": "temporal_pattern",
                            "connected_entities": users_in_hour[:6],
                            "pivot_entity": f"Hour {hour}:00",
                            "correlation_reasons": reasons,
                            "confidence_score": round(confidence, 4),
                            "event_count": len(hour_data),
                            "risk_level": "High" if avg_risk > 60 else "Medium" if avg_risk > 30 else "Low",
                        })
        except Exception as e:
            logger.warning(f"Temporal correlation failed: {e}")

        # ── 3. Behavioral similarity correlations ──────────────
        try:
            if "activity_type" in df.columns:
                suspicious_activities = ["DATA_EXFILTRATION", "C2_COMMUNICATION",
                                          "LATERAL_MOVEMENT", "PRIVILEGE_ESCALATION"]
                for activity in suspicious_activities:
                    users_with_activity = df[df["activity_type"] == activity]["user_id"].unique()
                    if len(users_with_activity) < 2:
                        continue

                    activity_data = df[df["activity_type"] == activity]
                    avg_risk = float(activity_data[risk_col].mean()) if risk_col in activity_data.columns else 0

                    reasons = [
                        f"Same attack type: {activity.replace('_', ' ').lower()}",
                        f"Behavioral pattern match across {len(users_with_activity)} users",
                    ]

                    # Check for shared IPs
                    shared_ips = activity_data.groupby("ip_address")["user_id"].nunique()
                    multi_user_ips = shared_ips[shared_ips > 1]
                    if len(multi_user_ips) > 0:
                        reasons.append(f"Shared infrastructure: {len(multi_user_ips)} common IPs")

                    confidence = min(avg_risk / 100 * 0.9, 1.0)

                    cases.append({
                        "case_id": f"CASE-BHV-{str(uuid.uuid5(uuid.NAMESPACE_DNS, activity))[:8].upper()}",
                        "correlation_type": "behavior_match",
                        "connected_entities": list(users_with_activity[:6]),
                        "pivot_entity": activity,
                        "correlation_reasons": reasons,
                        "confidence_score": round(confidence, 4),
                        "event_count": len(activity_data),
                        "risk_level": "High" if avg_risk > 60 else "Medium" if avg_risk > 30 else "Low",
                    })
        except Exception as e:
            logger.warning(f"Behavioral correlation failed: {e}")

        # Sort by confidence
        cases.sort(key=lambda c: c["confidence_score"], reverse=True)
        logger.info(f"Generated {len(cases)} explainable correlation cases")
        return cases
