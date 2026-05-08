"""
NetworkX-based graph engine for entity correlation.
"""
import networkx as nx
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Tuple
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)


class GraphEngine:
    """
    Graph-based correlation engine using NetworkX.
    
    Builds a heterogeneous graph with nodes representing:
    - Users
    - IP addresses
    - Devices
    - Activities/Events
    
    Edges represent relationships with weights derived from
    frequency, risk scores, and temporal proximity.
    """

    def __init__(self):
        self.graph = nx.Graph()

    def build_graph(self, df: pd.DataFrame) -> nx.Graph:
        """Construct the correlation graph from forensic data."""
        self.graph = nx.Graph()
        logger.info(f"Building correlation graph from {len(df)} records...")

        # ── Add User Nodes ──────────────────────────────────────
        for user in df["user_id"].unique():
            user_data = df[df["user_id"] == user]
            avg_risk = float(user_data.get("ensemble_score", user_data.get("risk_score_label", pd.Series([0]))).mean())
            anomaly_count = int(user_data.get("anomaly_flag", pd.Series([0])).sum())
            self.graph.add_node(
                f"user:{user}",
                label=user,
                type="user",
                risk_score=round(avg_risk, 2),
                event_count=len(user_data),
                anomaly_count=anomaly_count,
            )

        # ── Add IP Nodes ────────────────────────────────────────
        for ip in df["ip_address"].unique():
            ip_data = df[df["ip_address"] == ip]
            avg_risk = float(ip_data.get("ensemble_score", ip_data.get("risk_score_label", pd.Series([0]))).mean())
            self.graph.add_node(
                f"ip:{ip}",
                label=ip,
                type="ip",
                risk_score=round(avg_risk, 2),
                event_count=len(ip_data),
            )

        # ── Add Device Nodes ────────────────────────────────────
        if "device_id" in df.columns:
            for device in df["device_id"].unique():
                dev_data = df[df["device_id"] == device]
                self.graph.add_node(
                    f"device:{device}",
                    label=device,
                    type="device",
                    risk_score=0,
                    event_count=len(dev_data),
                )

        # ── Add Edges ───────────────────────────────────────────
        edge_weights = defaultdict(float)
        edge_counts = defaultdict(int)

        for _, row in df.iterrows():
            user_node = f"user:{row['user_id']}"
            ip_node = f"ip:{row['ip_address']}"
            risk = row.get("ensemble_score", row.get("risk_score_label", 0))
            if isinstance(risk, (int, float)):
                risk_val = float(risk)
            else:
                risk_val = 0.0

            # User ↔ IP edge
            edge_key = (user_node, ip_node)
            edge_weights[edge_key] += risk_val
            edge_counts[edge_key] += 1

            # User ↔ Device edge
            if "device_id" in row and pd.notna(row.get("device_id")):
                dev_node = f"device:{row['device_id']}"
                dev_key = (user_node, dev_node)
                edge_weights[dev_key] += risk_val * 0.5
                edge_counts[dev_key] += 1

        for (src, tgt), total_risk in edge_weights.items():
            count = edge_counts[(src, tgt)]
            avg_weight = total_risk / count if count > 0 else 0
            self.graph.add_edge(
                src, tgt,
                weight=round(avg_weight, 3),
                count=count,
                relationship="connected_to",
            )

        logger.info(f"Graph built: {self.graph.number_of_nodes()} nodes, {self.graph.number_of_edges()} edges")
        return self.graph

    def detect_suspicious_clusters(self, min_risk: float = 30.0) -> List[Dict[str, Any]]:
        """Find suspicious clusters using community detection."""
        suspicious = []

        # Find connected components
        components = list(nx.connected_components(self.graph))

        for i, component in enumerate(components):
            subgraph = self.graph.subgraph(component)
            
            # Calculate cluster risk
            risks = []
            for node in component:
                node_data = self.graph.nodes[node]
                risks.append(node_data.get("risk_score", 0))

            avg_risk = np.mean(risks) if risks else 0

            if avg_risk >= min_risk or len(component) >= 3:
                users = [n for n in component if n.startswith("user:")]
                ips = [n for n in component if n.startswith("ip:")]
                
                suspicious.append({
                    "cluster_id": i,
                    "size": len(component),
                    "avg_risk": round(avg_risk, 2),
                    "users": [n.replace("user:", "") for n in users],
                    "ips": [n.replace("ip:", "") for n in ips],
                    "density": round(nx.density(subgraph), 4),
                    "node_ids": list(component),
                })

        suspicious.sort(key=lambda x: x["avg_risk"], reverse=True)
        return suspicious

    def find_attack_patterns(self) -> List[Dict[str, Any]]:
        """Detect repeated attack patterns through graph analysis."""
        patterns = []

        # Find high-centrality nodes (potential attack targets/sources)
        if self.graph.number_of_nodes() == 0:
            return patterns

        try:
            betweenness = nx.betweenness_centrality(self.graph, weight="weight")
        except Exception:
            betweenness = {}

        # Top central nodes
        sorted_nodes = sorted(betweenness.items(), key=lambda x: x[1], reverse=True)

        for node, centrality in sorted_nodes[:10]:
            node_data = self.graph.nodes[node]
            neighbors = list(self.graph.neighbors(node))
            
            if centrality > 0.05 and node_data.get("risk_score", 0) > 20:
                patterns.append({
                    "node": node,
                    "label": node_data.get("label", ""),
                    "type": node_data.get("type", ""),
                    "centrality": round(centrality, 4),
                    "risk_score": node_data.get("risk_score", 0),
                    "connected_entities": len(neighbors),
                    "pattern_type": "hub_node",
                })

        return patterns

    def to_serializable(self) -> Dict[str, Any]:
        """Convert graph to JSON-serializable format for frontend."""
        nodes = []
        for node_id, data in self.graph.nodes(data=True):
            nodes.append({
                "id": node_id,
                "label": data.get("label", node_id),
                "type": data.get("type", "unknown"),
                "risk_score": data.get("risk_score", 0),
                "metadata": {k: v for k, v in data.items() if k not in ("label", "type", "risk_score")},
            })

        edges = []
        for src, tgt, data in self.graph.edges(data=True):
            edges.append({
                "source": src,
                "target": tgt,
                "weight": data.get("weight", 1),
                "relationship": data.get("relationship", "connected_to"),
                "metadata": {"count": data.get("count", 1)},
            })

        return {"nodes": nodes, "edges": edges}
