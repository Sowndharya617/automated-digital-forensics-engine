"""
Data generator — produces a realistic CICIDS2017/UNSW-NB15-inspired dataset.
"""
import pandas as pd
import numpy as np
import random
import uuid
import os
from datetime import datetime, timedelta


def generate_forensic_dataset(num_records: int = 10000) -> pd.DataFrame:
    """
    Generate synthetic forensic log data inspired by CICIDS2017 and UNSW-NB15.
    
    Features:
    - log_id: Unique identifier for each log entry
    - timestamp: ISO-format datetime of the event
    - user_id: User responsible for the action
    - ip_address: Source IP address
    - dest_ip: Destination IP address
    - src_port: Source port number
    - dest_port: Destination port number
    - protocol: Network protocol (TCP, UDP, ICMP)
    - activity_type: Type of network/system activity
    - crime_type: Category of cybercrime (phishing, brute_force, etc.)
    - status: Outcome of the activity
    - bytes_sent: Data volume sent
    - bytes_received: Data volume received
    - duration: Connection duration in seconds
    - device_id: Device identifier
    - device_type: Type of device (laptop, server, mobile, etc.)
    - geo_location: Geographic location of source
    - location_city: City-level location detail
    - location_country: Country of origin
    - risk_score_label: Pre-computed risk label for training
    """
    np.random.seed(42)
    random.seed(42)

    # ── Entity Pools ────────────────────────────────────────────
    normal_ips = [f"192.168.1.{i}" for i in range(1, 51)]
    malicious_ips = ["10.0.0.5", "10.0.0.9", "172.16.0.99", "203.0.113.42", "198.51.100.7"]
    all_ips = normal_ips + malicious_ips

    users = [f"user_{i:03d}" for i in range(1, 31)]
    threat_actors = ["user_001", "user_007", "user_013", "user_022", "user_029"]

    devices = [f"device_{i:02d}" for i in range(1, 16)]
    device_types = ["laptop", "desktop", "server", "mobile", "tablet", "iot_sensor", "workstation"]
    locations = ["US-East", "US-West", "EU-Central", "AP-Southeast", "Unknown", "TOR-Exit"]
    protocols = ["TCP", "UDP", "ICMP", "HTTP", "HTTPS", "SSH", "DNS"]
    
    normal_activities = ["LOGIN", "DOWNLOAD", "UPLOAD", "BROWSE", "API_CALL"]
    suspicious_activities = ["FAILED_LOGIN", "PORT_SCAN", "DATA_EXFILTRATION",
                             "EXECUTE_SCRIPT", "PRIVILEGE_ESCALATION",
                             "LATERAL_MOVEMENT", "C2_COMMUNICATION"]
    all_activities = normal_activities + suspicious_activities

    # ── Crime type mapping ─────────────────────────────────────
    crime_types = ["phishing", "brute_force", "data_exfiltration", "account_takeover"]
    activity_to_crime = {
        "FAILED_LOGIN": "brute_force",
        "PORT_SCAN": "brute_force",
        "DATA_EXFILTRATION": "data_exfiltration",
        "EXECUTE_SCRIPT": "account_takeover",
        "PRIVILEGE_ESCALATION": "account_takeover",
        "LATERAL_MOVEMENT": "data_exfiltration",
        "C2_COMMUNICATION": "phishing",
    }

    # ── Location pools ─────────────────────────────────────────
    city_country_map = {
        "US-East": [("New York", "USA"), ("Washington D.C.", "USA"), ("Miami", "USA"), ("Boston", "USA")],
        "US-West": [("San Francisco", "USA"), ("Los Angeles", "USA"), ("Seattle", "USA"), ("Portland", "USA")],
        "EU-Central": [("London", "UK"), ("Berlin", "Germany"), ("Amsterdam", "Netherlands"), ("Paris", "France")],
        "AP-Southeast": [("Singapore", "Singapore"), ("Tokyo", "Japan"), ("Mumbai", "India"), ("Sydney", "Australia")],
        "Unknown": [("Unknown", "Unknown")],
        "TOR-Exit": [("TOR Node", "Anonymous"), ("Dark Relay", "Anonymous")],
    }

    dest_ips = [f"10.10.{random.randint(1,10)}.{random.randint(1,254)}" for _ in range(30)]
    common_ports = [22, 80, 443, 8080, 3306, 5432, 27017, 8443]

    # ── Generate Records ────────────────────────────────────────
    base_time = datetime.now() - timedelta(days=30)
    data = []

    for i in range(num_records):
        is_anomaly = random.random() < 0.08  # 8% anomaly rate
        is_attack_campaign = random.random() < 0.02  # 2% organized attacks

        if is_attack_campaign:
            user = random.choice(threat_actors)
            ip = random.choice(malicious_ips)
            activity = random.choice(["DATA_EXFILTRATION", "C2_COMMUNICATION", "LATERAL_MOVEMENT"])
            crime_type = activity_to_crime.get(activity, random.choice(crime_types))
            status = "SUCCESS"
            risk_score = round(random.uniform(0.85, 1.0), 3)
            bytes_sent = random.randint(50000, 500000)
            bytes_recv = random.randint(1000, 5000)
            duration = round(random.uniform(0.1, 2.0), 2)
            dest_port = random.choice([4444, 8888, 9999, 1337])
            location = random.choice(["TOR-Exit", "Unknown"])
            dev_type = random.choice(["server", "workstation"])
        elif is_anomaly:
            user = random.choice(users)
            ip = random.choice(malicious_ips + normal_ips[:5])
            activity = random.choice(suspicious_activities)
            crime_type = activity_to_crime.get(activity, random.choice(crime_types))
            status = random.choice(["FAILED", "DENIED", "SUCCESS"])
            risk_score = round(random.uniform(0.6, 0.95), 3)
            bytes_sent = random.randint(10000, 200000)
            bytes_recv = random.randint(500, 50000)
            duration = round(random.uniform(0.01, 30.0), 2)
            dest_port = random.choice(common_ports + [4444, 8888])
            location = random.choice(locations)
            dev_type = random.choice(device_types)
        else:
            user = random.choice(users)
            ip = random.choice(normal_ips)
            activity = random.choice(normal_activities)
            crime_type = "none"
            status = random.choice(["SUCCESS", "SUCCESS", "SUCCESS", "FAILED"])
            risk_score = round(random.uniform(0.0, 0.35), 3)
            bytes_sent = random.randint(100, 10000)
            bytes_recv = random.randint(100, 50000)
            duration = round(random.uniform(0.1, 120.0), 2)
            dest_port = random.choice(common_ports)
            location = random.choice(locations[:4])
            dev_type = random.choice(["laptop", "desktop", "mobile"])

        timestamp = base_time + timedelta(
            minutes=random.randint(0, 43200),
            seconds=random.randint(0, 59)
        )

        # Location detail
        city_country = random.choice(city_country_map.get(location, [("Unknown", "Unknown")]))

        data.append({
            "log_id": str(uuid.uuid4()),
            "timestamp": timestamp.isoformat(),
            "user_id": user,
            "ip_address": ip,
            "dest_ip": random.choice(dest_ips),
            "src_port": random.randint(1024, 65535),
            "dest_port": dest_port,
            "protocol": random.choice(protocols),
            "activity_type": activity,
            "crime_type": crime_type,
            "status": status,
            "bytes_sent": bytes_sent,
            "bytes_received": bytes_recv,
            "duration": duration,
            "device_id": random.choice(devices),
            "device_type": dev_type,
            "geo_location": location,
            "location_city": city_country[0],
            "location_country": city_country[1],
            "risk_score_label": risk_score,
        })

    df = pd.DataFrame(data)
    df = df.sort_values("timestamp").reset_index(drop=True)
    return df


def save_dataset(df: pd.DataFrame, path: str = None) -> str:
    """Save dataset to CSV."""
    if path is None:
        path = os.path.join(os.path.dirname(__file__), "..", "datasets", "forensic_logs.csv")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=False)
    return path


if __name__ == "__main__":
    print("Generating forensic dataset (10,000 records)...")
    df = generate_forensic_dataset(10000)
    path = save_dataset(df)
    print(f"✅ Dataset saved to: {path}")
    print(f"   Shape: {df.shape}")
    print(f"   Anomaly rate: {(df['risk_score_label'] > 0.5).mean():.1%}")
    print(f"   Crime types: {df['crime_type'].value_counts().to_dict()}")
    print(f"\nSample records:")
    print(df.head(3).to_string())
