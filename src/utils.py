"""
Utility functions for the BIS Recommendation Engine
"""
import json
import os
from typing import Dict, List, Any
import hashlib


def load_json(filepath: str) -> Dict[str, Any]:
    """Load JSON file"""
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(data: Dict[str, Any], filepath: str):
    """Save data to JSON file"""
    os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def format_recommendation_for_display(standard_code: str, title: str, rationale: str, score: float) -> Dict:
    """Format recommendation for UI display"""
    return {
        "code": standard_code,
        "title": title,
        "rationale": rationale,
        "confidence": f"{score * 100:.1f}%"
    }


def calculate_metrics(results: List[Dict], ground_truth: List[Dict]) -> Dict[str, float]:
    """
    Calculate Hit Rate @3, MRR @5, and Latency
    
    Args:
        results: List of {id, retrieved_standards, latency_seconds}
        ground_truth: List of {id, expected_standards}
    """
    hit_rate_at_3 = 0
    mrr_at_5 = 0
    total_latency = 0
    count = 0

    for result in results:
        query_id = result.get("id")
        retrieved = result.get("retrieved_standards", [])[:5]
        latency = result.get("latency_seconds", 0)

        # Find ground truth for this query
        ground = next((g for g in ground_truth if g.get("id") == query_id), None)
        if not ground:
            continue

        expected = ground.get("expected_standards", [])
        total_latency += latency
        count += 1

        # Hit Rate @3
        retrieved_at_3 = retrieved[:3]
        if any(std in expected for std in retrieved_at_3):
            hit_rate_at_3 += 1

        # MRR @5
        for rank, std in enumerate(retrieved, 1):
            if std in expected:
                mrr_at_5 += 1 / rank
                break

    if count == 0:
        return {"hit_rate_at_3": 0, "mrr_at_5": 0, "avg_latency": 0}

    return {
        "hit_rate_at_3": (hit_rate_at_3 / count) * 100,
        "mrr_at_5": mrr_at_5 / count,
        "avg_latency": total_latency / count
    }


def validate_output_format(output_data: List[Dict]) -> bool:
    """Validate output JSON format against schema"""
    required_fields = {"id", "retrieved_standards", "latency_seconds"}

    for item in output_data:
        if not isinstance(item, dict):
            return False
        if not required_fields.issubset(item.keys()):
            return False
        if not isinstance(item["retrieved_standards"], list):
            return False
        if not isinstance(item["latency_seconds"], (int, float)):
            return False

    return True
