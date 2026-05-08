"""
Criminal Profiling Engine — generates structured criminal profiles
from ML pipeline results.
"""
import random
import uuid
import logging
from datetime import datetime
from typing import Dict, Any, List
import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)

# ── Alias Name Pool ─────────────────────────────────────────────
FIRST_NAMES = [
    "Alex", "Jordan", "Morgan", "Casey", "Riley", "Taylor", "Quinn",
    "Avery", "Reese", "Dakota", "Cameron", "Skyler", "Blake", "Finley",
    "Rowan", "Emerson", "Hayden", "Sage", "Phoenix", "River",
    "Marcus", "Elena", "Viktor", "Natasha", "Dmitri", "Yuki",
    "Rajesh", "Liang", "Omar", "Sophia", "Ivan", "Kai", "Zara",
]

LAST_NAMES = [
    "Volkov", "Nakamura", "Chen", "Petrov", "Moretti", "Kim",
    "Reyes", "Johansson", "Das", "Weber", "Laurent", "Okafor",
    "Santos", "Kozlov", "Tanaka", "Mueller", "Andersen", "Fischer",
    "Rivera", "Nguyen", "Blackwell", "Cross", "Stone", "Frost",
]


def _generate_alias(user_id: str) -> str:
    """Generate a deterministic but realistic alias for a user."""
    seed_val = hash(user_id) % 10000
    rng = random.Random(seed_val)
    first = rng.choice(FIRST_NAMES)
    last = rng.choice(LAST_NAMES)
    return f"{first} {last}"


def _determine_behavior_pattern(user_df: pd.DataFrame) -> str:
    """Determine the dominant behavior pattern for a user."""
    patterns = []

    # Check for repeated login failures
    if "status" in user_df.columns:
        fail_count = (user_df["status"] == "FAILED").sum() + (user_df["status"] == "DENIED").sum()
        if fail_count > 3:
            patterns.append("repeated login failures")

    # Check for data exfiltration
    if "activity_type" in user_df.columns:
        activities = user_df["activity_type"].value_counts()
        if "DATA_EXFILTRATION" in activities:
            patterns.append("data exfiltration")
        if "C2_COMMUNICATION" in activities:
            patterns.append("command & control communication")
        if "LATERAL_MOVEMENT" in activities:
            patterns.append("lateral network movement")
        if "PRIVILEGE_ESCALATION" in activities:
            patterns.append("privilege escalation attempts")
        if "PORT_SCAN" in activities:
            patterns.append("port scanning")
        if "EXECUTE_SCRIPT" in activities:
            patterns.append("malicious script execution")

    # Check for multi-location access
    if "geo_location" in user_df.columns:
        unique_locs = user_df["geo_location"].nunique()
        if unique_locs >= 3:
            patterns.append("multi-location access")

    # Check for unusual hours
    if "hour" in user_df.columns:
        night_activity = ((user_df["hour"] >= 22) | (user_df["hour"] <= 5)).sum()
        if night_activity > 5:
            patterns.append("unusual hour activity")

    # High data transfer
    if "bytes_sent" in user_df.columns:
        avg_bytes = user_df["bytes_sent"].mean()
        if avg_bytes > 50000:
            patterns.append("high volume data transfers")

    if not patterns:
        patterns.append("normal usage pattern")

    return ", ".join(patterns[:3])


def _get_linked_crimes(user_df: pd.DataFrame) -> List[str]:
    """Extract linked crime events for a user."""
    crimes = []

    if "crime_type" in user_df.columns:
        crime_counts = user_df[user_df["crime_type"] != "none"]["crime_type"].value_counts()
        for crime, count in crime_counts.items():
            crimes.append(f"{crime} ({count} events)")

    if "activity_type" in user_df.columns:
        suspicious = ["DATA_EXFILTRATION", "C2_COMMUNICATION", "LATERAL_MOVEMENT",
                       "PRIVILEGE_ESCALATION", "PORT_SCAN", "EXECUTE_SCRIPT"]
        for act in suspicious:
            count = (user_df["activity_type"] == act).sum()
            if count > 0:
                crimes.append(f"{act.lower().replace('_', ' ')} ({count}x)")

    # Deduplicate
    return list(dict.fromkeys(crimes))[:6]


def generate_criminal_profiles(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Generate structured criminal profiles from analyzed forensic data.
    
    Each profile contains:
    - user_id, alias_name, risk_level, anomaly_score
    - behavior_pattern, linked_crimes
    - last_activity_timestamp, geolocation
    
    Returns JSON-serializable list (MongoDB-ready).
    """
    profiles = []

    risk_col = "ensemble_score" if "ensemble_score" in df.columns else "risk_score_label"

    for user_id in df["user_id"].unique():
        try:
            user_df = df[df["user_id"] == user_id].copy()

            # Compute risk metrics
            avg_risk = float(user_df[risk_col].mean()) if risk_col in user_df.columns else 0
            anomaly_count = int(user_df.get("anomaly_flag", pd.Series([0] * len(user_df))).sum())
            anomaly_score = round(avg_risk, 2)

            # Determine risk level
            if avg_risk > 65:
                risk_level = "High"
            elif avg_risk > 35:
                risk_level = "Medium"
            else:
                risk_level = "Low"

            # Last activity
            if "timestamp" in user_df.columns:
                user_df_ts = user_df.copy()
                user_df_ts["timestamp"] = pd.to_datetime(user_df_ts["timestamp"], errors="coerce")
                last_ts = user_df_ts["timestamp"].max()
                last_activity = last_ts.isoformat() if pd.notna(last_ts) else "Unknown"
            else:
                last_activity = "Unknown"

            # Geolocation
            if "geo_location" in user_df.columns:
                top_location = user_df["geo_location"].mode()
                geo = str(top_location.iloc[0]) if len(top_location) > 0 else "Unknown"
            else:
                geo = "Unknown"

            # Location detail
            location_detail = {}
            if "location_city" in user_df.columns:
                location_detail["city"] = user_df["location_city"].mode().iloc[0] if len(user_df["location_city"].mode()) > 0 else "Unknown"
            if "location_country" in user_df.columns:
                location_detail["country"] = user_df["location_country"].mode().iloc[0] if len(user_df["location_country"].mode()) > 0 else "Unknown"
            if "geo_location" in user_df.columns:
                location_detail["region"] = geo
                location_detail["all_locations"] = user_df["geo_location"].value_counts().to_dict()

            # Device info
            device_info = {}
            if "device_id" in user_df.columns:
                device_info["primary_device"] = user_df["device_id"].mode().iloc[0] if len(user_df["device_id"].mode()) > 0 else "Unknown"
                device_info["devices_used"] = int(user_df["device_id"].nunique())
            if "device_type" in user_df.columns:
                device_info["device_types"] = user_df["device_type"].value_counts().to_dict()

            profile = {
                "profile_id": f"PRF-{str(uuid.uuid5(uuid.NAMESPACE_DNS, user_id))[:8].upper()}",
                "user_id": user_id,
                "alias_name": _generate_alias(user_id),
                "risk_level": risk_level,
                "anomaly_score": anomaly_score,
                "anomaly_count": anomaly_count,
                "total_events": len(user_df),
                "unique_ips": int(user_df["ip_address"].nunique()) if "ip_address" in user_df.columns else 0,
                "behavior_pattern": _determine_behavior_pattern(user_df),
                "linked_crimes": _get_linked_crimes(user_df),
                "last_activity_timestamp": last_activity,
                "geolocation": geo,
                "location_detail": location_detail,
                "device_info": device_info,
                "ip_addresses": user_df["ip_address"].unique().tolist()[:5] if "ip_address" in user_df.columns else [],
                "activity_summary": user_df["activity_type"].value_counts().to_dict() if "activity_type" in user_df.columns else {},
                "status_summary": user_df["status"].value_counts().to_dict() if "status" in user_df.columns else {},
            }

            profiles.append(profile)
        except Exception as e:
            logger.warning(f"Failed to generate profile for {user_id}: {e}")
            continue

    # Sort by risk (high risk first)
    profiles.sort(key=lambda p: p["anomaly_score"], reverse=True)
    logger.info(f"Generated {len(profiles)} criminal profiles")
    return profiles
