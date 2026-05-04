"""
Utility script to generate sample test data for development and testing
"""
import json
import os
from datetime import datetime


def create_sample_queries():
    """Create sample queries for testing"""
    queries = [
        {
            "id": "query_001",
            "query": "We manufacture Portland cement for use in concrete construction. What BIS standards should we comply with?"
        },
        {
            "id": "query_002",
            "query": "Our company produces concrete for building structures. Which standards apply?"
        },
        {
            "id": "query_003",
            "query": "I am making steel reinforcement bars for construction. What Indian standards must I follow?"
        },
        {
            "id": "query_004",
            "query": "We supply coarse and fine aggregates for concrete production. What specifications are required?"
        },
        {
            "id": "query_005",
            "query": "Manufacturing concrete blocks for building applications. Which standards are mandatory?"
        },
        {
            "id": "query_006",
            "query": "Producing bricks for construction. What are the BIS requirements?"
        },
        {
            "id": "query_007",
            "query": "We design and construct residential buildings. What design standards apply?"
        },
        {
            "id": "query_008",
            "query": "Installing building hardware like doors and windows. What standards should we follow?"
        },
        {
            "id": "query_009",
            "query": "Calculating structural loads for building design. Which standard is applicable?"
        },
        {
            "id": "query_010",
            "query": "Producing precast concrete elements. What specifications are required?"
        }
    ]
    return queries


def create_ground_truth():
    """Create ground truth for evaluation"""
    ground_truth = [
        {
            "id": "query_001",
            "expected_standards": ["IS 3956:2021", "IS 456:2000"]
        },
        {
            "id": "query_002",
            "expected_standards": ["IS 456:2000", "IS 383:2016"]
        },
        {
            "id": "query_003",
            "expected_standards": ["IS 1786:2015", "IS 456:2000"]
        },
        {
            "id": "query_004",
            "expected_standards": ["IS 383:2016", "IS 2116:1980"]
        },
        {
            "id": "query_005",
            "expected_standards": ["IS 2185:2019", "IS 456:2000"]
        },
        {
            "id": "query_006",
            "expected_standards": ["IS 3495:2008", "IS 1077:2016"]
        },
        {
            "id": "query_007",
            "expected_standards": ["IS 875:2015", "IS 456:2000"]
        },
        {
            "id": "query_008",
            "expected_standards": ["IS 1199:1959", "IS 6313:2016"]
        },
        {
            "id": "query_009",
            "expected_standards": ["IS 875:2015", "IS 1893:2016"]
        },
        {
            "id": "query_010",
            "expected_standards": ["IS 456:2000", "IS 13369:2016"]
        }
    ]
    return ground_truth


def save_test_data():
    """Save test data to files"""
    data_dir = os.path.join(os.path.dirname(__file__), "data")
    os.makedirs(data_dir, exist_ok=True)

    # Save sample queries
    queries = create_sample_queries()
    queries_file = os.path.join(data_dir, "sample_queries.json")
    with open(queries_file, 'w', encoding='utf-8') as f:
        json.dump(queries, f, indent=2, ensure_ascii=False)
    print(f"✓ Sample queries saved to {queries_file}")

    # Save ground truth
    ground_truth = create_ground_truth()
    ground_truth_file = os.path.join(data_dir, "ground_truth.json")
    with open(ground_truth_file, 'w', encoding='utf-8') as f:
        json.dump(ground_truth, f, indent=2, ensure_ascii=False)
    print(f"✓ Ground truth saved to {ground_truth_file}")

    return queries_file, ground_truth_file


if __name__ == "__main__":
    print("Creating sample test data...")
    save_test_data()
    print("✅ Test data generation complete!")
