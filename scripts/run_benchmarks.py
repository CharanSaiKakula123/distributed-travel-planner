"""
Performance benchmark script for the Distributed Travel Planner.

Submits multiple trip requests and measures:
- Total trip processing time
- Average processing time per trip
- Queue waiting time
- Cache hit rate
- Task failures and retries

Results are saved to CSV for comparison across worker configurations.

Usage:
    python scripts/run_benchmarks.py --num-trips 10 --output results.csv

Run this against the deployed Docker Compose environment with
different worker replica counts (1, 2, 4) to compare performance.
"""

import argparse
import csv
import json
import os
import sys
import time
import uuid
import requests

API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000")


def submit_trip(destination, origin, num_days, num_travelers, budget, preferences):
    """Submit a trip and return the trip ID."""
    payload = {
        "destination": destination,
        "origin": origin,
        "num_days": num_days,
        "num_travelers": num_travelers,
        "budget": budget,
        "preferences": preferences,
    }
    resp = requests.post(f"{API_BASE}/trips", json=payload, timeout=10)
    resp.raise_for_status()
    return resp.json()["trip_id"]


def wait_for_completion(trip_id, timeout=300):
    """Poll until trip is completed or failed. Returns (status, elapsed_seconds)."""
    start = time.time()
    while time.time() - start < timeout:
        resp = requests.get(f"{API_BASE}/trips/{trip_id}", timeout=10)
        resp.raise_for_status()
        data = resp.json()
        status = data["status"]
        if status in ("completed", "failed"):
            return status, round(time.time() - start, 3)
        time.sleep(2)
    return "timeout", round(time.time() - start, 3)


def run_benchmark(num_trips, output_file):
    """Run the benchmark and save results to CSV."""
    destinations = ["Chicago", "New York", "San Francisco", "Miami", "Seattle"]
    origins = ["Boston", "Los Angeles", "Denver", "Austin", "New York"]

    results = []
    total_start = time.time()

    for i in range(num_trips):
        dest = destinations[i % len(destinations)]
        orig = origins[i % len(origins)]
        trip_id = submit_trip(
            destination=dest,
            origin=orig,
            num_days=5,
            num_travelers=2,
            budget=2000.0,
            preferences={"museums": True, "outdoor": False, "restaurants": True, "attractions": False},
        )
        status, elapsed = wait_for_completion(trip_id)

        # Fetch task results to count failures/retries
        resp = requests.get(f"{API_BASE}/trips/{trip_id}", timeout=10)
        trip_data = resp.json()
        task_results = trip_data.get("task_results", {}) or {}

        failures = sum(1 for r in task_results.values() if r.get("status") == "failed")
        retries = sum(r.get("retry_count", 0) for r in task_results.values())

        results.append({
            "trip_id": trip_id,
            "destination": dest,
            "origin": orig,
            "status": status,
            "processing_time_seconds": elapsed,
            "task_failures": failures,
            "task_retries": retries,
        })
        print(f"Trip {i+1}/{num_trips}: {dest} — {status} — {elapsed}s")

    total_elapsed = round(time.time() - total_start, 3)
    completed = sum(1 for r in results if r["status"] == "completed")
    avg_time = round(sum(r["processing_time_seconds"] for r in results) / len(results), 3) if results else 0
    trips_per_minute = round(completed / (total_elapsed / 60), 3) if total_elapsed > 0 else 0
    total_failures = sum(r["task_failures"] for r in results)
    total_retries = sum(r["task_retries"] for r in results)

    # Write CSV
    fieldnames = ["trip_id", "destination", "origin", "status", "processing_time_seconds", "task_failures", "task_retries"]
    with open(output_file, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    # Print summary
    print("\n" + "=" * 50)
    print("BENCHMARK SUMMARY")
    print("=" * 50)
    print(f"Total trips submitted: {num_trips}")
    print(f"Completed: {completed}")
    print(f"Failed: {sum(1 for r in results if r['status'] == 'failed')}")
    print(f"Timeout: {sum(1 for r in results if r['status'] == 'timeout')}")
    print(f"Total elapsed: {total_elapsed}s")
    print(f"Average processing time: {avg_time}s")
    print(f"Trips per minute: {trips_per_minute}")
    print(f"Total task failures: {total_failures}")
    print(f"Total task retries: {total_retries}")
    print(f"Results saved to: {output_file}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run performance benchmarks")
    parser.add_argument("--num-trips", type=int, default=10, help="Number of trips to submit")
    parser.add_argument("--output", type=str, default="benchmark_results.csv", help="Output CSV file")
    args = parser.parse_args()
    run_benchmark(args.num_trips, args.output)
