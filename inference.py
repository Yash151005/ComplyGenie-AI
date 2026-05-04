#!/usr/bin/env python3
"""
Main Inference Script for BIS Standards Recommendation Engine
Entry point for automated evaluation by judges

Usage:
    python inference.py --input hidden_dataset.json --output results.json
"""
import argparse
import json
import time
import sys
from typing import List, Dict, Any
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.rag_pipeline import RAGPipeline
from src.utils import validate_output_format
from src.config import RECOMMENDATIONS_COUNT


def load_sample_documents() -> Dict[str, str]:
    """Load sample BIS standards documents"""
    return {
        "is_3956": """IS 3956:2021 - BUREAU OF INDIAN STANDARDS
        Specification for Portland Cement
        
        This standard covers the specification for Portland cement used in concrete and mortar.
        Key requirements: Fineness, strength development, chemical composition.
        Applicable to: All cement manufacturing and usage in India.""",
        
        "is_456": """IS 456:2000 - CODE OF PRACTICE FOR PLAIN AND REINFORCED CONCRETE
        
        This is the main code for design and construction of concrete structures.
        Covers: Design principles, material specifications, construction practices.
        Mandatory for: All structural concrete design in India.""",
        
        "is_383": """IS 383:2016 - SPECIFICATION FOR COARSE AND FINE AGGREGATES FROM NATURAL SOURCES FOR CONCRETE
        
        Specification for aggregates used in concrete production.
        Requirements: Grading, cleanliness, strength properties.
        Applications: All concrete construction.""",
        
        "is_1199": """IS 1199:1959 - CODE OF PRACTICE FOR SELECTION, INSTALLATION AND MAINTENANCE OF BUILDING HARDWARE
        
        Guidelines for building hardware selection and installation.
        Covers: Doors, windows, locks, hinges specifications.""",
        
        "is_875": """IS 875:2015 - CODE OF PRACTICE FOR DESIGN LOADS (OTHER THAN EARTHQUAKE) FOR BUILDINGS AND STRUCTURES
        
        Design loads specification for building design.
        Includes: Dead load, live load, wind load, snow load provisions.""",
    }


def run_inference(input_file: str, output_file: str) -> bool:
    """
    Run inference on input queries and save results
    
    Args:
        input_file: Path to input JSON file with queries
        output_file: Path to output JSON file for results
        
    Returns:
        True if successful, False otherwise
    """
    try:
        # Load input queries
        print(f"Loading queries from {input_file}...")
        with open(input_file, 'r', encoding='utf-8') as f:
            queries = json.load(f)

        if not isinstance(queries, list):
            print("Error: Input file must contain a JSON array of queries")
            return False

        # Initialize pipeline
        print("Initializing RAG pipeline...")
        documents = load_sample_documents()
        pipeline = RAGPipeline()
        pipeline.initialize(documents)

        # Process queries
        results = []
        print(f"Processing {len(queries)} queries...")

        for query_item in queries:
            query_id = query_item.get("id")
            query_text = query_item.get("query")

            if not query_id or not query_text:
                print(f"Warning: Skipping invalid query item: {query_item}")
                continue

            try:
                # Run inference
                start_time = time.time()
                recommendations, latency = pipeline.process_query(query_text, top_k=RECOMMENDATIONS_COUNT)
                end_time = time.time()

                # Extract standard codes from recommendations
                retrieved_standards = [rec.standard_code for rec in recommendations]

                # Create result entry
                result = {
                    "id": query_id,
                    "retrieved_standards": retrieved_standards,
                    "latency_seconds": float(end_time - start_time)
                }

                results.append(result)
                print(f"✓ Query {query_id}: {len(retrieved_standards)} standards retrieved ({latency:.2f}s)")

            except Exception as e:
                print(f"Error processing query {query_id}: {str(e)}")
                # Add failed query with empty results
                results.append({
                    "id": query_id,
                    "retrieved_standards": [],
                    "latency_seconds": 0.0
                })

        # Validate output format
        if not validate_output_format(results):
            print("Error: Output format validation failed")
            return False

        # Save results
        print(f"Saving results to {output_file}...")
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)

        print(f"✅ Successfully processed {len(results)} queries")
        print(f"📊 Results saved to {output_file}")

        return True

    except FileNotFoundError:
        print(f"Error: Input file not found: {input_file}")
        return False
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON in input file: {input_file}")
        return False
    except Exception as e:
        print(f"Error during inference: {str(e)}")
        return False


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="BIS Standards Recommendation Engine - Inference Script"
    )
    parser.add_argument(
        "--input",
        required=True,
        help="Path to input JSON file containing queries"
    )
    parser.add_argument(
        "--output",
        required=True,
        help="Path to output JSON file for results"
    )

    args = parser.parse_args()

    success = run_inference(args.input, args.output)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
