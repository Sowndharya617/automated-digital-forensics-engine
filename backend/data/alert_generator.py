"""
Human-readable alert generator — converts raw anomalies into
understandable alert messages for forensic investigators.
"""
import logging
from typing import Dict, Any, List
import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)


def _describe_activity(activity: str) -> str:
    """Convert activity type to human-readable description."""
    descriptions = {
        "FAILED_LOGIN": "failed login attempt",
        "PORT_SCAN": "port scanning activity",
        "DATA_EXFILTRATION": "data exfiltration behavior",
        "EXECUTE_SCRIPT": "suspicious script execution",
        "PRIVILEGE_ESCALATION": "privilege escalation attempt",
        "LATERAL_MOVEMENT": "lateral network movement",
        "C2_COMMUNICATION": "command & control communication",
        "LOGIN": "login activity",
        "DOWNLOAD": "file download",
        "UPLOAD": "file upload",
        "BROWSE": "browsing activity",
        "API_CALL": "API call",
    }
    return descriptions.get(activity, activity.lower().replace("_", " "))


def _describe_crime(crime_type: str) -> str:
    """Convert crime type to human-readable description."""
    descriptions = {
        "phishing": "phishing campaign",
        "brute_force": "brute force attack",
        "data_exfiltration": "data theft operation",
        "account_takeover": "account takeover attempt",
        "none": "no criminal classification",
    }
    return descriptions.get(crime_type, crime_type)


def generate_human_alerts(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Generate human-readable alerts from analyzed forensic data.
    
    Returns a list of alert objects, each containing:
    - id, severity, title, description
    - user_id, ip_address, activity_type
    - risk_score, timestamp
    - explanation: human-readable reason for the alert
    """
    risk_col = "ensemble_score" if "ensemble_score" in df.columns else "risk_score_label"
    alerts = []

    # ── Per-user behavior alerts ────────────────────────────────
    for user_id in df["user_id"].unique():
        try:
            user_df = df[df["user_id"] == user_id]
            avg_risk = float(user_df[risk_col].mean()) if risk_col in user_df.columns else 0
            anomaly_count = int(user_df.get("anomaly_flag", pd.Series([0] * len(user_df))).sum())

            if avg_risk < 35 and anomaly_count == 0:
                continue

            explanations = []

            # Multi-location check
            if "geo_location" in user_df.columns:
                unique_locs = user_df["geo_location"].nunique()
                if unique_locs >= 3:
                    loc_list = user_df["geo_location"].unique()[:4].tolist()
                    explanations.append(
                        f"User {user_id} shows abnormal login behavior across {unique_locs} locations ({', '.join(loc_list)})"
                    )

            # Failed login pattern
            if "status" in user_df.columns:
                fail_count = (user_df["status"].isin(["FAILED", "DENIED"])).sum()
                if fail_count >= 3:
                    explanations.append(
                        f"User {user_id} had {fail_count} failed/denied access attempts — possible brute force"
                    )

            # Data exfiltration pattern
            if "activity_type" in user_df.columns:
                exfil_count = (user_df["activity_type"] == "DATA_EXFILTRATION").sum()
                if exfil_count > 0:
                    explanations.append(
                        f"Pattern matches previous data exfiltration activity ({exfil_count} events detected)"
                    )

                c2_count = (user_df["activity_type"] == "C2_COMMUNICATION").sum()
                if c2_count > 0:
                    explanations.append(
                        f"Detected {c2_count} command & control communication events — possible malware"
                    )

                lateral = (user_df["activity_type"] == "LATERAL_MOVEMENT").sum()
                if lateral > 0:
                    explanations.append(
                        f"User {user_id} performed {lateral} lateral movement operations across the network"
                    )

                priv_esc = (user_df["activity_type"] == "PRIVILEGE_ESCALATION").sum()
                if priv_esc > 0:
                    explanations.append(
                        f"Detected {priv_esc} privilege escalation attempts — unauthorized access risk"
                    )

            # Night activity
            if "hour" in user_df.columns:
                night = ((user_df["hour"] >= 22) | (user_df["hour"] <= 5)).sum()
                if night > 5:
                    explanations.append(
                        f"Unusual activity pattern: {night} events detected during off-hours (10PM-5AM)"
                    )

            # High data transfer
            if "bytes_sent" in user_df.columns:
                total_bytes = user_df["bytes_sent"].sum()
                if total_bytes > 500000:
                    mb = round(total_bytes / 1048576, 2)
                    explanations.append(
                        f"High volume data transfer detected: {mb} MB sent — possible data leak"
                    )

            # Multi-IP usage
            if "ip_address" in user_df.columns:
                unique_ips = user_df["ip_address"].nunique()
                if unique_ips >= 4:
                    explanations.append(
                        f"User accessed system from {unique_ips} different IP addresses — credential sharing suspected"
                    )

            if not explanations:
                if avg_risk > 50:
                    explanations.append(
                        f"User {user_id} has elevated risk score ({avg_risk:.1f}%) with {anomaly_count} anomalies detected"
                    )
                else:
                    continue

            # Determine severity
            if avg_risk > 70:
                severity = "critical"
                title = f"🔴 Critical Threat: {user_id}"
            elif avg_risk > 50:
                severity = "high"
                title = f"🟠 High Risk Activity: {user_id}"
            elif avg_risk > 35:
                severity = "medium"
                title = f"🟡 Suspicious Behavior: {user_id}"
            else:
                severity = "low"
                title = f"🟢 Anomaly Detected: {user_id}"

            # Get recent IP and activity
            latest = user_df.iloc[-1] if len(user_df) > 0 else {}

            alert = {
                "id": f"ALERT-{user_id.upper().replace('_', '')}",
                "severity": severity,
                "title": title,
                "description": explanations[0] if explanations else "Anomalous activity detected",
                "explanations": explanations,
                "user_id": user_id,
                "ip_address": str(latest.get("ip_address", "Unknown")),
                "activity_type": str(latest.get("activity_type", "Unknown")),
                "crime_type": str(latest.get("crime_type", "none")) if "crime_type" in user_df.columns else "none",
                "risk_score": round(avg_risk, 2),
                "anomaly_count": anomaly_count,
                "total_events": len(user_df),
                "timestamp": str(latest.get("timestamp", "")),
                "locations": user_df["geo_location"].unique().tolist() if "geo_location" in user_df.columns else [],
            }

            alerts.append(alert)

        except Exception as e:
            logger.warning(f"Alert generation failed for {user_id}: {e}")
            continue

    # Sort by risk score descending
    alerts.sort(key=lambda a: a["risk_score"], reverse=True)
    logger.info(f"Generated {len(alerts)} human-readable alerts")
    return alerts
