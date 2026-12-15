"""
Full Benchmark Orchestrator — Kelompok 22 (12S3102 Basis Data Lanjut, IT Del)
=============================================================================
Runs the identical workload sequentially against Amazon DynamoDB Local and
Firebase Firestore Emulator so both databases never compete for host CPU/I/O,
then generates comparison tables and 300 DPI charts automatically.

Quick dry-run (1,000 records, 1 run):
  python scripts/run_all.py --dataset data/arxiv_100k.parquet --limit 1000 --runs 1 --read-ops 200 --update-ops 200 --filter-ops 30 --agg-ops 10

Official full benchmark (100,000 records, 3 runs):
  python scripts/run_all.py --dataset data/arxiv_100k.parquet --runs 3
"""

from __future__ import annotations

import argparse
import subprocess
import sys


def run_step(cmd: list[str]) -> None:
    print(f"\n>>> Running: {' '.join(cmd)}")
    res = subprocess.run(cmd, check=False)
    if res.returncode != 0:
        sys.exit(res.returncode)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run full fair Firestore vs DynamoDB benchmark pipeline.")
    parser.add_argument("--dataset", type=str, default="data/arxiv_100k.parquet")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--read-ops", type=int, default=5_000)
    parser.add_argument("--update-ops", type=int, default=5_000)
    parser.add_argument("--filter-ops", type=int, default=200)
    parser.add_argument("--agg-ops", type=int, default=50)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    common_flags = [
        "--dataset", args.dataset,
        "--runs", str(args.runs),
        "--workers", str(args.workers),
        "--read-ops", str(args.read_ops),
        "--update-ops", str(args.update_ops),
        "--filter-ops", str(args.filter_ops),
        "--agg-ops", str(args.agg_ops),
        "--seed", str(args.seed),
    ]
    if args.limit is not None:
        common_flags.extend(["--limit", str(args.limit)])

    run_step([sys.executable, "scripts/benchmark_dynamodb.py", *common_flags])
    run_step([sys.executable, "scripts/benchmark_firestore.py", *common_flags])
    run_step([sys.executable, "scripts/analyze_results.py"])
    run_step([sys.executable, "scripts/generate_architecture_diagram.py"])
    print("\n=== FULL BENCHMARK PIPELINE COMPLETED SUCCESSFULLY ===")


if __name__ == "__main__":
    main()
