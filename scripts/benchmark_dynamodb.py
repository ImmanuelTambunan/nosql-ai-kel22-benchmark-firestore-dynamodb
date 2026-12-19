"""
Amazon DynamoDB Benchmark Suite — Kelompok 22 (12S3102 Basis Data Lanjut, IT Del)
Penanggung Jawab Utama: Immanuel Alexander Tambunan (12S24034)
=================================================================================
Executes 3 independent fair benchmark runs against Amazon DynamoDB Local covering:
  1. bulk_insert       : Bulk load of N=100,000 arXiv records + 384-dim embeddings
  2. read_by_key       : 5,000 random point lookups by primary key (paper_id)
  3. filter_query      : 200 filtered range queries on GSI_CategoryYear (limit 100)
  4. aggregation_count : 50 category COUNT aggregations via GSI_CategoryYear
  5. partial_update    : 5,000 partial updates (version_count & last_indexed_at)

Usage:
  python scripts/benchmark_dynamodb.py --dataset data/arxiv_100k.parquet --runs 3
"""

from __future__ import annotations

import argparse
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError
import pandas as pd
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

TABLE_NAME = "arxiv_papers"
GSI_NAME = "GSI_CategoryYear"


def make_client(workers: int) -> Any:
    endpoint = os.getenv("DYNAMODB_ENDPOINT", "http://localhost:8000")
    cfg = Config(
        max_pool_connections=max(32, workers * 4),
        retries={"max_attempts": 5, "mode": "standard"},
    )
    return boto3.client(
        "dynamodb",
        endpoint_url=endpoint,
        region_name=os.getenv("AWS_DEFAULT_REGION", "ap-southeast-1"),
        aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID", "dummy"),
        aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY", "dummy"),
        config=cfg,
    )


def reset_table(client: Any) -> None:
    """Drop and recreate the DynamoDB table + GSI cleanly before each run."""
    try:
        client.delete_table(TableName=TABLE_NAME)
        waiter = client.get_waiter("table_not_exists")
        waiter.wait(TableName=TABLE_NAME, WaiterConfig={"Delay": 1, "MaxAttempts": 30})
    except ClientError as exc:
        if exc.response["Error"]["Code"] != "ResourceNotFoundException":
            raise

    client.create_table(
        TableName=TABLE_NAME,
        AttributeDefinitions=[
            {"AttributeName": "paper_id", "AttributeType": "S"},
            {"AttributeName": "primary_category", "AttributeType": "S"},
            {"AttributeName": "year_paper_id", "AttributeType": "S"},
        ],
        KeySchema=[
            {"AttributeName": "paper_id", "KeyType": "HASH"},
        ],
        GlobalSecondaryIndexes=[
            {
                "IndexName": GSI_NAME,
                "KeySchema": [
                    {"AttributeName": "primary_category", "KeyType": "HASH"},
                    {"AttributeName": "year_paper_id", "KeyType": "RANGE"},
                ],
                "Projection": {"ProjectionType": "ALL"},
            }
        ],
        BillingMode="PAY_PER_REQUEST",
    )
    waiter = client.get_waiter("table_exists")
    waiter.wait(TableName=TABLE_NAME, WaiterConfig={"Delay": 1, "MaxAttempts": 30})


def row_to_ddb_item(row: dict[str, Any]) -> dict[str, Any]:
    """Serialize one arXiv record into DynamoDB low-level AttributeValue format."""
    paper_id = str(row["paper_id"])
    year = int(row["year"])
    authors = [str(a) for a in row["authors"]]
    categories = [str(c) for c in row["categories"]]
    emb_bytes = bytes(row["embedding_f32"])

    return {
        "paper_id": {"S": paper_id},
        "title": {"S": str(row["title"])},
        "abstract": {"S": str(row["abstract"])},
        "authors": {"L": [{"S": a} for a in authors]},
        "primary_category": {"S": str(row["primary_category"])},
        "categories": {"L": [{"S": c} for c in categories]},
        "year": {"N": str(year)},
        "year_paper_id": {"S": f"{year:04d}#{paper_id}"},
        "version_count": {"N": str(int(row["version_count"]))},
        "abstract_len": {"N": str(int(row["abstract_len"]))},
        "embedding_dim": {"N": str(int(row["embedding_dim"]))},
        "embedding_f32": {"B": emb_bytes},
    }


def _write_batch(client: Any, items: list[dict[str, Any]]) -> float:
    """Write up to 25 items via BatchWriteItem with UnprocessedItems retry."""
    request_items = {
        TABLE_NAME: [{"PutRequest": {"Item": item}} for item in items]
    }
    t0 = time.perf_counter()
    attempt = 0
    while request_items:
        resp = client.batch_write_item(RequestItems=request_items)
        unprocessed = resp.get("UnprocessedItems", {})
        if unprocessed and unprocessed.get(TABLE_NAME):
            attempt += 1
            time.sleep(min(0.05 * attempt, 0.5))
            request_items = unprocessed
        else:
            break
    return (time.perf_counter() - t0) * 1000.0


def run_bulk_insert(
    client: Any,
    items: list[dict[str, Any]],
    workers: int,
    batch_size: int = 25,
) -> tuple[dict[str, Any], list[float]]:
    batches = [items[i : i + batch_size] for i in range(0, len(items), batch_size)]
    batch_latencies: list[float] = []

    t_wall0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(_write_batch, client, b) for b in batches]
        for fut in tqdm(as_completed(futures), total=len(futures), desc="DynamoDB Bulk Insert", unit="batch"):
            batch_latencies.append(fut.result())
    wall_sec = time.perf_counter() - t_wall0

    desc = client.describe_table(TableName=TABLE_NAME)["Table"]
    gsi_list = desc.get("GlobalSecondaryIndexes", [])
    gsi_size = sum(int(g.get("IndexSizeBytes", 0)) for g in gsi_list)
    table_size = int(desc.get("TableSizeBytes", 0))
    stats = summarize_latencies(
        operation="bulk_insert",
        latencies_ms=batch_latencies,
        total_wall_seconds=wall_sec,
        total_ops=len(items),
        extra={
            "batch_size": batch_size,
            "num_batches": len(batches),
            "reported_table_size_bytes": table_size,
            "reported_gsi_size_bytes": gsi_size,
            "reported_total_storage_bytes": table_size + gsi_size,
            "reported_item_count": int(desc.get("ItemCount", 0)),
        },
    )
    return stats, batch_latencies


def run_read_by_key(client: Any, keys: list[str]) -> tuple[dict[str, Any], list[float]]:
    latencies: list[float] = []
    found = 0
    t_wall0 = time.perf_counter()
    for pid in tqdm(keys, desc="DynamoDB Read by Key", unit="op"):
        t0 = time.perf_counter()
        resp = client.get_item(
            TableName=TABLE_NAME,
            Key={"paper_id": {"S": pid}},
            ConsistentRead=True,
        )
        latencies.append((time.perf_counter() - t0) * 1000.0)
        if "Item" in resp:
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
    client: Any,
    queries: list[tuple[str, int]],
    limit: int = 100,
) -> tuple[dict[str, Any], list[float]]:
    latencies: list[float] = []
    total_returned = 0
    t_wall0 = time.perf_counter()
    for category, min_year in tqdm(queries, desc="DynamoDB Filter Query", unit="q"):
        t0 = time.perf_counter()
        resp = client.query(
            TableName=TABLE_NAME,
            IndexName=GSI_NAME,
            KeyConditionExpression="primary_category = :cat AND year_paper_id >= :yr",
            ExpressionAttributeValues={
                ":cat": {"S": category},
                ":yr": {"S": f"{min_year:04d}#"},
            },
            Limit=limit,
        )
        latencies.append((time.perf_counter() - t0) * 1000.0)
        total_returned += int(resp.get("Count", 0))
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
    client: Any,
    categories: list[str],
) -> tuple[dict[str, Any], list[float]]:
    """Count total records per category using GSI Select='COUNT' with full pagination."""
    latencies: list[float] = []
    total_counted = 0
    t_wall0 = time.perf_counter()
    for category in tqdm(categories, desc="DynamoDB Count Agg", unit="q"):
        t0 = time.perf_counter()
        count = 0
        last_key = None
        while True:
            kwargs: dict[str, Any] = {
                "TableName": TABLE_NAME,
                "IndexName": GSI_NAME,
                "KeyConditionExpression": "primary_category = :cat",
                "ExpressionAttributeValues": {":cat": {"S": category}},
                "Select": "COUNT",
            }
            if last_key:
                kwargs["ExclusiveStartKey"] = last_key
            resp = client.query(**kwargs)
            count += int(resp.get("Count", 0))
            last_key = resp.get("LastEvaluatedKey")
            if not last_key:
                break
        latencies.append((time.perf_counter() - t0) * 1000.0)
        total_counted += count
    wall_sec = time.perf_counter() - t_wall0
    stats = summarize_latencies(
        operation="aggregation_count",
        latencies_ms=latencies,
        total_wall_seconds=wall_sec,
        total_ops=len(categories),
        extra={"sum_of_counts": total_counted},
    )
    return stats, latencies


def run_partial_updates(client: Any, keys: list[str]) -> tuple[dict[str, Any], list[float]]:
    latencies: list[float] = []
    ts = now_iso()
    t_wall0 = time.perf_counter()
    for pid in tqdm(keys, desc="DynamoDB Update", unit="op"):
        t0 = time.perf_counter()
        client.update_item(
            TableName=TABLE_NAME,
            Key={"paper_id": {"S": pid}},
            UpdateExpression="SET version_count = version_count + :inc, last_indexed_at = :ts",
            ExpressionAttributeValues={
                ":inc": {"N": "1"},
                ":ts": {"S": ts},
            },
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
    output_dir: str,
) -> None:
    client = make_client(workers)
    print(f"[DynamoDB] Pre-serializing {len(df):,} items...")
    items = [row_to_ddb_item(row) for row in df.to_dict(orient="records")]

    all_run_records: list[dict[str, Any]] = []
    last_run_latencies: dict[str, list[float]] = {}

    for run_idx in range(1, runs + 1):
        print(f"\n================ DynamoDB Run {run_idx}/{runs} ================")
        reset_table(client)

        ops_results = [
            run_bulk_insert(client, items, workers=workers),
            run_read_by_key(client, plan.read_keys),
            run_filter_queries(client, plan.filter_queries),
            run_aggregation_count(client, plan.agg_categories),
            run_partial_updates(client, plan.update_keys),
        ]

        for stats, raw_lats in ops_results:
            stats["database"] = "dynamodb"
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

    metadata = get_runtime_metadata("dynamodb", len(df), runs, workers)
    metadata["endpoint"] = os.getenv("DYNAMODB_ENDPOINT", "http://localhost:8000")
    csv_path, json_path = save_benchmark_outputs(
        database="dynamodb",
        run_records=all_run_records,
        raw_latencies=last_run_latencies,
        metadata=metadata,
        output_dir=output_dir,
    )
    print(f"\n[DynamoDB] Saved raw results to:\n  - {csv_path}\n  - {json_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark Amazon DynamoDB Local (Kelompok 22)")
    parser.add_argument("--dataset", type=str, default="data/arxiv_100k.parquet")
    parser.add_argument("--limit", type=int, default=None, help="Optional record cap for dry-run")
    parser.add_argument("--runs", type=int, default=3, help="Number of independent runs (min 3)")
    parser.add_argument("--workers", type=int, default=8, help="Concurrent batch workers")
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
    execute_benchmark(df, plan, runs=args.runs, workers=args.workers, output_dir=args.output_dir)


if __name__ == "__main__":
    main()
