"""
Firebase Firestore Benchmark Suite — Kelompok 22 (12S3102 Basis Data Lanjut, IT Del)
Penanggung Jawab Utama: Choqy Pananda Sirait (12S24012)
===================================================================================
Executes 3 independent fair benchmark runs against Firebase Firestore Emulator:
  1. bulk_insert       : Bulk load of N=100,000 arXiv records + 384-dim embeddings
  2. read_by_key       : 5,000 random point lookups by Document ID (paper_id)
  3. filter_query      : 200 filtered range queries (primary_category + year, limit 100)
  4. aggregation_count : 50 server-side COUNT() aggregations per category
  5. partial_update    : 5,000 partial updates (version_count & last_indexed_at)

Usage:
  python scripts/benchmark_firestore.py --dataset data/arxiv_100k.parquet --runs 3
"""

from __future__ import annotations

import argparse
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any

import pandas as pd
import requests
from google.auth.credentials import AnonymousCredentials
from google.cloud import firestore
from google.cloud.firestore_v1.base_query import FieldFilter
from tqdm import tqdm

from benchmark_common import (
    WorkloadPlan,
    build_workload_plan,
    get_runtime_metadata,
    load_dataset_dataframe,
    now_iso,
    save_benchmark_outputs,
    summarize_latencies,
)

COLLECTION_NAME = "arxiv_papers"


def make_client() -> tuple[firestore.Client, str, str]:
    host = os.getenv("FIRESTORE_EMULATOR_HOST", "localhost:8080")
    project_id = os.getenv("FIRESTORE_PROJECT_ID", "demo-kel22-benchmark")
    os.environ["FIRESTORE_EMULATOR_HOST"] = host
    client = firestore.Client(project=project_id, credentials=AnonymousCredentials())
    return client, host, project_id


def reset_emulator(host: str, project_id: str) -> None:
    """Clear all documents from Firestore Emulator cleanly before each run."""
    url = f"http://{host}/emulator/v1/projects/{project_id}/databases/(default)/documents"
    print("[Firestore] Clearing emulator state...")
    resp = requests.delete(url, timeout=180)
    resp.raise_for_status()


def row_to_firestore_doc(row: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    """Serialize one arXiv record into a Firestore document dict."""
    paper_id = str(row["paper_id"])
    doc = {
        "paper_id": paper_id,
        "title": str(row["title"]),
        "abstract": str(row["abstract"]),
        "authors": [str(a) for a in row["authors"]],
        "primary_category": str(row["primary_category"]),
        "categories": [str(c) for c in row["categories"]],
        "year": int(row["year"]),
        "version_count": int(row["version_count"]),
        "abstract_len": int(row["abstract_len"]),
        "embedding_dim": int(row["embedding_dim"]),
        "embedding_f32": bytes(row["embedding_f32"]),
    }
    return paper_id, doc


def _write_batch(client: firestore.Client, docs: list[tuple[str, dict[str, Any]]]) -> float:
    """Commit up to 400 documents via Firestore WriteBatch (limit: 500 ops / 10 MiB)."""
    t0 = time.perf_counter()
    batch = client.batch()
    col_ref = client.collection(COLLECTION_NAME)
    for doc_id, payload in docs:
        batch.set(col_ref.document(doc_id), payload)
    batch.commit()
    return (time.perf_counter() - t0) * 1000.0


def run_bulk_insert(
    client: firestore.Client,
    docs: list[tuple[str, dict[str, Any]]],
    workers: int,
    batch_size: int = 400,
) -> tuple[dict[str, Any], list[float]]:
    batches = [docs[i : i + batch_size] for i in range(0, len(docs), batch_size)]
    batch_latencies: list[float] = []

    t_wall0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(_write_batch, client, b) for b in batches]
        for fut in tqdm(as_completed(futures), total=len(futures), desc="Firestore Bulk Insert", unit="batch"):
            batch_latencies.append(fut.result())
    wall_sec = time.perf_counter() - t_wall0

    # Compute exact raw payload size + official Firestore document storage estimate
    # (doc path + 32 B overhead + UTF-8 field names/values + array/bytes payload)
    exact_doc_storage_bytes = 0
    for pid, d in docs:
        doc_path_bytes = len("arxiv_papers") + 1 + len(pid.encode("utf-8")) + 1 + 16
        fields_bytes = (
            len("paper_id") + 1 + len(pid.encode("utf-8")) + 1
            + len("title") + 1 + len(d["title"].encode("utf-8")) + 1
            + len("abstract") + 1 + len(d["abstract"].encode("utf-8")) + 1
            + len("authors") + 1 + sum(len(a.encode("utf-8")) + 1 for a in d["authors"])
            + len("primary_category") + 1 + len(d["primary_category"].encode("utf-8")) + 1
            + len("categories") + 1 + sum(len(c.encode("utf-8")) + 1 for c in d["categories"])
            + len("year") + 1 + 8
            + len("version_count") + 1 + 8
            + len("abstract_len") + 1 + 8
            + len("embedding_dim") + 1 + 8
            + len("embedding_f32") + 1 + len(d["embedding_f32"])
        )
        exact_doc_storage_bytes += doc_path_bytes + fields_bytes + 32
    stats = summarize_latencies(
        operation="bulk_insert",
        latencies_ms=batch_latencies,
        total_wall_seconds=wall_sec,
        total_ops=len(docs),
        extra={
            "batch_size": batch_size,
            "num_batches": len(batches),
            "estimated_firestore_doc_storage_bytes": int(exact_doc_storage_bytes),
        },
    )
    return stats, batch_latencies


def run_read_by_key(client: firestore.Client, keys: list[str]) -> tuple[dict[str, Any], list[float]]:
    col_ref = client.collection(COLLECTION_NAME)
    latencies: list[float] = []
    found = 0
    t_wall0 = time.perf_counter()
    for pid in tqdm(keys, desc="Firestore Read by Key", unit="op"):
        t0 = time.perf_counter()
        snap = col_ref.document(pid).get()
        latencies.append((time.perf_counter() - t0) * 1000.0)
        if snap.exists:
            found += 1
    wall_sec = time.perf_counter() - t_wall0
    stats = summarize_latencies(
        operation="read_by_key",
        latencies_ms=latencies,
        total_wall_seconds=wall_sec,
        total_ops=len(keys),
        extra={"records_found": found},
    )
    return stats, latencies


def run_filter_queries(
    client: firestore.Client,
    queries: list[tuple[str, int]],
    limit: int = 100,
) -> tuple[dict[str, Any], list[float]]:
    col_ref = client.collection(COLLECTION_NAME)
    latencies: list[float] = []
    total_returned = 0
    t_wall0 = time.perf_counter()
    for category, min_year in tqdm(queries, desc="Firestore Filter Query", unit="q"):
        t0 = time.perf_counter()
        q = (
            col_ref.where(filter=FieldFilter("primary_category", "==", category))
            .where(filter=FieldFilter("year", ">=", min_year))
            .limit(limit)
        )
        results = list(q.stream())
        latencies.append((time.perf_counter() - t0) * 1000.0)
        total_returned += len(results)
    wall_sec = time.perf_counter() - t_wall0
    stats = summarize_latencies(
        operation="filter_query",
        latencies_ms=latencies,
        total_wall_seconds=wall_sec,
        total_ops=len(queries),
        extra={"total_returned_items": total_returned, "query_limit": limit},
    )
    return stats, latencies


def run_aggregation_count(
    client: firestore.Client,
    categories: list[str],
) -> tuple[dict[str, Any], list[float]]:
    """Count total records per category using Firestore native server-side COUNT()."""
    col_ref = client.collection(COLLECTION_NAME)
    latencies: list[float] = []
    total_counted = 0
    t_wall0 = time.perf_counter()
    for category in tqdm(categories, desc="Firestore Count Agg", unit="q"):
        t0 = time.perf_counter()
        agg = col_ref.where(filter=FieldFilter("primary_category", "==", category)).count()
        res = agg.get()
        latencies.append((time.perf_counter() - t0) * 1000.0)
        total_counted += int(res[0][0].value)
    wall_sec = time.perf_counter() - t_wall0
    stats = summarize_latencies(
        operation="aggregation_count",
        latencies_ms=latencies,
        total_wall_seconds=wall_sec,
        total_ops=len(categories),
        extra={"sum_of_counts": total_counted},
    )
    return stats, latencies


def run_partial_updates(client: firestore.Client, keys: list[str]) -> tuple[dict[str, Any], list[float]]:
    col_ref = client.collection(COLLECTION_NAME)
    latencies: list[float] = []
    ts = now_iso()
    t_wall0 = time.perf_counter()
    for pid in tqdm(keys, desc="Firestore Update", unit="op"):
        t0 = time.perf_counter()
        col_ref.document(pid).update(
            {
                "version_count": firestore.Increment(1),
                "last_indexed_at": ts,
            }
        )
        latencies.append((time.perf_counter() - t0) * 1000.0)
    wall_sec = time.perf_counter() - t_wall0
    stats = summarize_latencies(
        operation="partial_update",
        latencies_ms=latencies,
        total_wall_seconds=wall_sec,
        total_ops=len(keys),
    )
    return stats, latencies


def execute_benchmark(
    df: pd.DataFrame,
    plan: WorkloadPlan,
    runs: int,
    workers: int,
    batch_size: int,
    output_dir: str,
) -> None:
    client, host, project_id = make_client()
    print(f"[Firestore] Pre-serializing {len(df):,} documents...")
    docs = [row_to_firestore_doc(row) for row in df.to_dict(orient="records")]

    all_run_records: list[dict[str, Any]] = []
    last_run_latencies: dict[str, list[float]] = {}

    for run_idx in range(1, runs + 1):
        print(f"\n================ Firestore Run {run_idx}/{runs} ================")
        reset_emulator(host, project_id)

        ops_results = [
            run_bulk_insert(client, docs, workers=workers, batch_size=batch_size),
            run_read_by_key(client, plan.read_keys),
            run_filter_queries(client, plan.filter_queries),
            run_aggregation_count(client, plan.agg_categories),
            run_partial_updates(client, plan.update_keys),
        ]

        for stats, raw_lats in ops_results:
            stats["database"] = "firestore"
            stats["run"] = run_idx
            all_run_records.append(stats)
            if run_idx == runs:
                last_run_latencies[stats["operation"]] = raw_lats
            print(
                f"  -> {stats['operation']:18s} | wall={stats['total_wall_seconds']:7.2f}s "
                f"| thr={stats['throughput_ops_per_sec']:9.2f} ops/s "
                f"| mean={stats['latency_mean_ms']:7.3f}ms "
                f"| p95={stats['latency_p95_ms']:7.3f}ms "
                f"| p99={stats['latency_p99_ms']:7.3f}ms"
            )

    metadata = get_runtime_metadata("firestore", len(df), runs, workers)
    metadata["emulator_host"] = host
    metadata["project_id"] = project_id
    csv_path, json_path = save_benchmark_outputs(
        database="firestore",
        run_records=all_run_records,
        raw_latencies=last_run_latencies,
        metadata=metadata,
        output_dir=output_dir,
    )
    print(f"\n[Firestore] Saved raw results to:\n  - {csv_path}\n  - {json_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark Firebase Firestore Emulator (Kelompok 22)")
    parser.add_argument("--dataset", type=str, default="data/arxiv_100k.parquet")
    parser.add_argument("--limit", type=int, default=None, help="Optional record cap for dry-run")
    parser.add_argument("--runs", type=int, default=3, help="Number of independent runs (min 3)")
    parser.add_argument("--workers", type=int, default=8, help="Concurrent batch workers")
    parser.add_argument("--batch-size", type=int, default=400, help="Firestore WriteBatch size (max 500)")
    parser.add_argument("--read-ops", type=int, default=5_000)
    parser.add_argument("--update-ops", type=int, default=5_000)
    parser.add_argument("--filter-ops", type=int, default=200)
    parser.add_argument("--agg-ops", type=int, default=50)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output-dir", type=str, default="results/raw")
    args = parser.parse_args()

    df = load_dataset_dataframe(args.dataset, limit=args.limit)
    plan = build_workload_plan(
        df,
        read_ops=args.read_ops,
        update_ops=args.update_ops,
        filter_ops=args.filter_ops,
        agg_ops=args.agg_ops,
        seed=args.seed,
    )
    execute_benchmark(
        df,
        plan,
        runs=args.runs,
        workers=args.workers,
        batch_size=args.batch_size,
        output_dir=args.output_dir,
    )


if __name__ == "__main__":
    main()
