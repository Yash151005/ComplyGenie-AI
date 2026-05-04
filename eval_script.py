#!/usr/bin/env python3
"""
Evaluation Script for BIS Standards Recommendation Engine
Calculates Hit Rate @3, MRR @5, and Average Latency

Usage:
    python eval_script.py --results team_results.json --ground_truth ground_truth.json
"""
import argparse
import json
import sys
from typing import List, Dict, Any


def calculate_hit_rate_at_k(retrieved_standards: List[str], expected_standards: List[str], k: int = 3) -> int:
    """Calculate if at least one expected standard is in top-k retrieved standards"""
    retrieved_at_k = retrieved_standards[:k]
    return 1 if any(std in expected_standards for std in retrieved_at_k) else 0


def calculate_mrr(retrieved_standards: List[str], expected_standards: List[str], k: int = 5) -> float:
    """Calculate Mean Reciprocal Rank"""
    retrieved_at_k = retrieved_standards[:k]
    for rank, std in enumerate(retrieved_at_k, 1):
        if std in expected_standards:
            return 1.0 / rank
    return 0.0


def evaluate(results_file: str, ground_truth_file: str) -> bool:
    """
    Evaluate results against ground truth
    
    Args:
        results_file: Path to team results JSON
        ground_truth_file: Path to ground truth JSON
        
    Returns:
        True if evaluation successful
    """
    try:
        # Load results
        print(f"Loading results from {results_file}...")
        with open(results_file, 'r', encoding='utf-8') as f:
            results = json.load(f)

        # Load ground truth
        print(f"Loading ground truth from {ground_truth_file}...")
        with open(ground_truth_file, 'r', encoding='utf-8') as f:
            ground_truth = json.load(f)

        # Validate format
        if not isinstance(results, list) or not isinstance(ground_truth, list):
            print("Error: Both files must contain JSON arrays")
            return False

        # Calculate metrics
        hit_rate_at_3 = 0
        mrr_at_5 = 0
        total_latency = 0.0
        valid_queries = 0

        print("\n" + "="*70)
        print("EVALUATION RESULTS")
        print("="*70)

        for result in results:
            result_id = result.get("id")
            retrieved_standards = result.get("retrieved_standards", [])
            latency = result.get("latency_seconds", 0)

            # Find ground truth for this query
            ground = next((g for g in ground_truth if g.get("id") == result_id), None)
            
            if not ground:
                print(f"⚠️  Query {result_id}: No ground truth found")
                continue

            expected_standards = ground.get("expected_standards", [])
            
            if not expected_standards:
                print(f"⚠️  Query {result_id}: Empty expected standards")
                continue

            # Calculate metrics
            hit = calculate_hit_rate_at_k(retrieved_standards, expected_standards, k=3)
            mrr = calculate_mrr(retrieved_standards, expected_standards, k=5)

            hit_rate_at_3 += hit
            mrr_at_5 += mrr
            total_latency += latency
            valid_queries += 1

            print(f"✓ Query {result_id}:")
            print(f"  - Hit @3: {hit} | MRR @5: {mrr:.3f} | Latency: {latency:.2f}s")

        # Calculate final metrics
        if valid_queries == 0:
            print("Error: No valid queries to evaluate")
            return False

        final_hit_rate = (hit_rate_at_3 / valid_queries) * 100
        final_mrr = mrr_at_5 / valid_queries
        avg_latency = total_latency / valid_queries

        print("\n" + "="*70)
        print("FINAL METRICS")
        print("="*70)
        print(f"Hit Rate @3:        {final_hit_rate:.2f}% (Target: >80%)")
        print(f"MRR @5:             {final_mrr:.3f} (Target: >0.7)")
        print(f"Average Latency:    {avg_latency:.2f}s (Target: <5s)")
        print("="*70)

        # Determine pass/fail
        hit_rate_pass = final_hit_rate > 80
        mrr_pass = final_mrr > 0.7
        latency_pass = avg_latency < 5.0

        status = "✅ PASS" if (hit_rate_pass and mrr_pass and latency_pass) else "❌ FAIL"
        print(f"\nOverall Status: {status}")

        return True

    except FileNotFoundError as e:
        print(f"Error: File not found: {e}")
        return False
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON: {e}")
        return False
    except Exception as e:
        print(f"Error during evaluation: {e}")
        return False


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="BIS Standards Recommendation Engine - Evaluation Script"
    )
    parser.add_argument(
        "--results",
        required=True,
        help="Path to team results JSON file"
    )
    parser.add_argument(
        "--ground_truth",
        required=True,
        help="Path to ground truth JSON file"
    )

    args = parser.parse_args()

    success = evaluate(args.results, args.ground_truth)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
