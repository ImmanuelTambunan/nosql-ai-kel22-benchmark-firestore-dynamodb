"""
Shared Benchmark Utilities — Kelompok 22 (12S3102 Basis Data Lanjut, IT Del)
===========================================================================
Guarantees identical workloads, deterministic query/key sampling, exact latency
statistics (mean, std, p50, p95, p99), and consistent JSON/CSV output formats
across Firebase Firestore and Amazon DynamoDB benchmarks.
"""

from __future__ import annotations

import json
import platform
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class WorkloadPlan:
    """Identical deterministic operation plan shared by both databases."""

    read_keys: list[str]
    update_keys: list[str]
    filter_queries: list[tuple[str, int]]
    agg_categories: list[str]


def load_dataset_dataframe(parquet_path: str | Path, limit: int | None = None) -> pd.DataFrame:
    path = Path(parquet_path)
    if not path.exists():
        raise FileNotFoundError(
            f"Dataset not found at '{path}'. Run `python scripts/prepare_dataset.py` first."
        )
    df = pd.read_parquet(path)
    if limit is not None and limit < len(df):
        df = df.iloc[:limit].copy()
    return df


def build_workload_plan(
    df: pd.DataFrame,
    read_ops: int = 5_000,
    update_ops: int = 5_000,
    filter_ops: int = 200,
    agg_ops: int = 50,
    seed: int = 42,
) -> WorkloadPlan:
    """Create identical deterministic key & query lists for fair A/B comparison."""
    rng = np.random.default_rng(seed)
    paper_ids = df["paper_id"].tolist()
    n = len(paper_ids)

    actual_reads = min(read_ops, n)
    actual_updates = min(update_ops, n)

    read_idx = rng.choice(n, size=actual_reads, replace=False)
    update_idx = rng.choice(n, size=actual_updates, replace=False)

    categories = df["primary_category"].value_counts().index.tolist()
    min_years = [2018, 2020, 2021, 2022, 2023]

    filter_queries = [
        (str(categories[int(rng.integers(0, len(categories)))]), int(min_years[int(rng.integers(0, len(min_years)))]))
        for _ in range(filter_ops)
    ]
    agg_categories = [
        str(categories[int(rng.integers(0, len(categories)))]) for _ in range(agg_ops)
    ]

    return WorkloadPlan(
        read_keys=[paper_ids[int(i)] for i in read_idx],
        update_keys=[paper_ids[int(i)] for i in update_idx],
        filter_queries=filter_queries,
        agg_categories=agg_categories,
    )


def summarize_latencies(
    operation: str,
    latencies_ms: list[float],
    total_wall_seconds: float,
    total_ops: int,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Compute exact latency percentiles, mean, std, and throughput (ops/sec)."""
    arr = np.asarray(latencies_ms, dtype=np.float64)
    result: dict[str, Any] = {
        "operation": operation,
        "total_ops": int(total_ops),
        "total_wall_seconds": round(float(total_wall_seconds), 4),
        "throughput_ops_per_sec": round(float(total_ops / total_wall_seconds), 2) if total_wall_seconds > 0 else 0.0,
        "latency_mean_ms": round(float(np.mean(arr)), 4) if arr.size else 0.0,
        "latency_std_ms": round(float(np.std(arr, ddof=1)), 4) if arr.size > 1 else 0.0,
        "latency_min_ms": round(float(np.min(arr)), 4) if arr.size else 0.0,
        "latency_p50_ms": round(float(np.percentile(arr, 50)), 4) if arr.size else 0.0,
        "latency_p95_ms": round(float(np.percentile(arr, 95)), 4) if arr.size else 0.0,
        "latency_p99_ms": round(float(np.percentile(arr, 99)), 4) if arr.size else 0.0,
        "latency_max_ms": round(float(np.max(arr)), 4) if arr.size else 0.0,
    }
    if extra:
        result.update(extra)
    return result


def aggregate_across_runs(run_records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Aggregate per-run metrics into mean and sample standard deviation across runs."""
    df = pd.DataFrame(run_records)
    numeric_cols = [
        "total_wall_seconds",
        "throughput_ops_per_sec",
        "latency_mean_ms",
        "latency_p50_ms",
        "latency_p95_ms",
        "latency_p99_ms",
    ]
    aggregated: list[dict[str, Any]] = []
    for op, group in df.groupby("operation", sort=False):
        row: dict[str, Any] = {
            "database": str(group["database"].iloc[0]),
            "operation": str(op),
            "runs": int(len(group)),
            "total_ops_per_run": int(group["total_ops"].iloc[0]),
        }
        for col in numeric_cols:
            vals = group[col].astype(float).to_numpy()
            row[f"{col}_mean"] = round(float(np.mean(vals)), 4)
            row[f"{col}_std"] = round(float(np.std(vals, ddof=1)), 4) if len(vals) > 1 else 0.0
        aggregated.append(row)
    return aggregated


def get_runtime_metadata(database: str, num_records: int, runs: int, workers: int) -> dict[str, Any]:
    return {
        "database": database,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "processor": platform.processor(),
        "num_records": int(num_records),
        "runs": int(runs),
        "bulk_workers": int(workers),
    }


def save_benchmark_outputs(
    database: str,
    run_records: list[dict[str, Any]],
    raw_latencies: dict[str, list[float]],
    metadata: dict[str, Any],
    output_dir: str | Path = "results/raw",
) -> tuple[Path, Path]:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    runs_csv = out / f"{database}_runs.csv"
    pd.DataFrame(run_records).to_csv(runs_csv, index=False)

    summary = {
        "metadata": metadata,
        "aggregated": aggregate_across_runs(run_records),
        "per_run": run_records,
    }
    summary_json = out / f"{database}_summary.json"
    summary_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # Save raw latency samples from the final run for distribution plots (box/CDF)
    lat_path = out / f"{database}_latencies_last_run.json"
    lat_path.write_text(json.dumps(raw_latencies), encoding="utf-8")

    return runs_csv, summary_json


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()
