"""
Benchmark v2 (perbandingan setara) - Kelompok 22, 12S3102 Basis Data Lanjut
===========================================================================
Menjalankan SATU varian untuk SATU blok. Restart container, isolasi, dan
pembacaan memory.peak dilakukan oleh scripts/run_v2.ps1 di host.

Varian:
  ddb_all    DynamoDB, GSI ProjectionType=ALL,       batch 25  (baseline v1)
  ddb_keys   DynamoDB, GSI ProjectionType=KEYS_ONLY, batch 25  (bulk + COUNT)
  ddb_nogsi  DynamoDB tanpa GSI,                     batch 25  (bulk saja)
  fs_400     Firestore, batch 400                              (baseline v1)
  fs_25      Firestore, batch 25 (jumlah round-trip = DynamoDB) (bulk saja)

Perbedaan dari v1: container baru tiap varian, pemanasan sebelum pengukuran,
COUNT diukur untuk ke-13 kategori, ID hasil filter dibandingkan antar-DB, dan
penyimpanan dihitung sebagai data + indeks untuk kedua basis data.
"""
from __future__ import annotations

import argparse
import gc
import hashlib
import json
import time
from pathlib import Path
from typing import Any, Callable

import numpy as np

from benchmark_common import get_runtime_metadata, load_dataset_dataframe, summarize_latencies

VARIANTS = {
    "ddb_all": {"engine": "dynamodb", "projection": "ALL", "batch": 25, "ops": ["read", "filter", "count", "update"]},
    "ddb_keys": {"engine": "dynamodb", "projection": "KEYS_ONLY", "batch": 25, "ops": ["count"]},
    "ddb_nogsi": {"engine": "dynamodb", "projection": None, "batch": 25, "ops": []},
    "fs_400": {"engine": "firestore", "projection": None, "batch": 400, "ops": ["read", "filter", "count", "update"]},
    "fs_25": {"engine": "firestore", "projection": None, "batch": 25, "ops": []},
}
FILTER_LIMIT = 100


# ---------------------------------------------------------------- workload ---
def build_plan(df: Any, block: int, n_read: int, n_update: int, n_filter: int, count_reps: int) -> dict[str, Any]:
    """Beban kerja sama untuk semua varian dalam satu blok, berbeda antar-blok."""
    rng = np.random.default_rng(4200 + block)
    ids = df["paper_id"].tolist()
    n = len(ids)
    cats = df["primary_category"].value_counts().index.tolist()
    years = [2018, 2020, 2021, 2022, 2023, 2024, 2025]

    def pick(k: int) -> list[str]:
        return [ids[int(i)] for i in rng.choice(n, size=min(k, n), replace=False)]

    count_order: list[str] = []
    for _ in range(count_reps):
        count_order += [cats[int(i)] for i in rng.permutation(len(cats))]
    return {
        "warm_keys": pick(500),
        "read_keys": pick(n_read),
        "update_keys": pick(n_update),
        "filters": [(cats[int(rng.integers(len(cats)))], years[int(rng.integers(len(years)))]) for _ in range(n_filter)],
        "count_order": count_order,
        "category_sizes": {str(k): int(v) for k, v in df["primary_category"].value_counts().items()},
    }


def timed(fn: Callable[[], Any]) -> tuple[float, Any]:
    t0 = time.perf_counter()
    out = fn()
    return (time.perf_counter() - t0) * 1000.0, out


def measure(name: str, calls: list[Callable[[], Any]]) -> tuple[dict[str, Any], list[float], list[Any]]:
    lats, outs = [], []
    t0 = time.perf_counter()
    for c in calls:
        ms, out = timed(c)
        lats.append(ms)
        outs.append(out)
    return summarize_latencies(name, lats, time.perf_counter() - t0, len(calls)), lats, outs


# ------------------------------------------------------ ukuran penyimpanan ---
def u8(s: Any) -> int:
    return len(str(s).encode("utf-8"))


def dynamodb_sizes(rows: list[dict[str, Any]]) -> dict[str, int]:
    """Aturan ukuran item AWS: nama + nilai atribut; +100 B overhead per item tabel/indeks."""
    def num(v: int) -> int:
        return (len(str(abs(int(v))).strip("0")) + 1) // 2 + 1

    base = full_idx = keys_idx = 0
    for r in rows:
        pid, cat = r["paper_id"], r["primary_category"]
        sort_key = f"{int(r['year']):04d}#{pid}"
        size = (
            8 + u8(pid) + 5 + u8(r["title"]) + 8 + u8(r["abstract"])
            + 7 + 3 + sum(u8(a) + 1 for a in r["authors"])
            + 16 + u8(cat) + 10 + 3 + sum(u8(c) + 1 for c in r["categories"])
            + 4 + num(r["year"]) + 13 + u8(sort_key)
            + 13 + num(r["version_count"]) + 12 + num(r["abstract_len"]) + 13 + num(r["embedding_dim"])
            + 13 + len(r["embedding_f32"])
        )
        keys = 8 + u8(pid) + 16 + u8(cat) + 13 + u8(sort_key)
        base += size + 100
        full_idx += size + 100
        keys_idx += keys + 100
    return {"data": base, "index_all": full_idx, "index_keys_only": keys_idx}


def firestore_sizes(rows: list[dict[str, Any]], collection: str = "arxiv_papers") -> dict[str, int]:
    """Rumus https://firebase.google.com/docs/firestore/storage-size (collection scope).

    Skalar: entri ascending + descending. Array: ascending + descending untuk
    seluruh array, plus satu entri array-contains per elemen. Nilai terindeks
    dipotong pada 1.500 byte. Induk koleksi akar dihitung 0 byte, jadi angka
    indeks ini adalah estimasi bawah.
    """
    exempt = {"embedding_f32", "abstract", "title"}
    data = idx_default = idx_exempt = 0
    for r in rows:
        name = len(collection) + 1 + u8(r["paper_id"]) + 1 + 16
        scalars = {k: u8(r[k]) + 1 for k in ("paper_id", "title", "abstract", "primary_category")}
        scalars.update({k: 8 for k in ("year", "version_count", "abstract_len", "embedding_dim")})
        scalars["embedding_f32"] = len(r["embedding_f32"])
        arrays = {k: [u8(x) + 1 for x in r[k]] for k in ("authors", "categories")}
        data += name + 32 + sum(len(k) + 1 + v for k, v in scalars.items()) + sum(len(k) + 1 + sum(v) for k, v in arrays.items())

        per_field = {k: 2 * (name + len(k) + 1 + min(v, 1500) + 32) for k, v in scalars.items()}
        for k, v in arrays.items():
            per_field[k] = 2 * (name + len(k) + 1 + min(sum(v), 1500) + 32)
            per_field[k] += sum(name + len(k) + 1 + min(x, 1500) + 32 for x in v)
        composite = name + scalars["primary_category"] + 8 + 32
        idx_default += composite + sum(per_field.values())
        idx_exempt += composite + sum(v for k, v in per_field.items() if k not in exempt)
    return {"data": data, "index_default": idx_default, "index_exempt": idx_exempt}


# ---------------------------------------------------------------- DynamoDB ---
class DynamoEngine:
    def __init__(self, projection: str | None, workers: int):
        import benchmark_dynamodb as m
        self.m, self.projection, self.workers = m, projection, workers
        self.client = m.make_client(workers)

    def create(self, table: str) -> None:
        attrs = [{"AttributeName": "paper_id", "AttributeType": "S"}]
        kw: dict[str, Any] = {}
        if self.projection:
            attrs += [{"AttributeName": a, "AttributeType": "S"} for a in ("primary_category", "year_paper_id")]
            kw["GlobalSecondaryIndexes"] = [{
                "IndexName": self.m.GSI_NAME,
                "KeySchema": [{"AttributeName": "primary_category", "KeyType": "HASH"},
                              {"AttributeName": "year_paper_id", "KeyType": "RANGE"}],
                "Projection": {"ProjectionType": self.projection},
            }]
        self.client.create_table(TableName=table, AttributeDefinitions=attrs, BillingMode="PAY_PER_REQUEST",
                                 KeySchema=[{"AttributeName": "paper_id", "KeyType": "HASH"}], **kw)
        self.client.get_waiter("table_exists").wait(TableName=table, WaiterConfig={"Delay": 1, "MaxAttempts": 30})

    def prepare(self, rows: list[dict[str, Any]]) -> list[Any]:
        return [self.m.row_to_ddb_item(r) for r in rows]

    def load(self, items: list[Any], batch: int, target: str) -> dict[str, Any]:
        original, self.m.TABLE_NAME = self.m.TABLE_NAME, target
        try:
            self.create(target)
            return self.m.run_bulk_insert(self.client, items, workers=self.workers, batch_size=batch)[0]
        finally:
            self.m.TABLE_NAME = original

    def drop_scratch(self, target: str) -> None:
        self.client.delete_table(TableName=target)

    def read(self, pid: str) -> bool:
        return "Item" in self.client.get_item(TableName=self.m.TABLE_NAME, Key={"paper_id": {"S": pid}}, ConsistentRead=True)

    def filter(self, cat: str, year: int) -> list[str]:
        resp = self.client.query(
            TableName=self.m.TABLE_NAME, IndexName=self.m.GSI_NAME, Limit=FILTER_LIMIT,
            KeyConditionExpression="primary_category = :c AND year_paper_id >= :y",
            ExpressionAttributeValues={":c": {"S": cat}, ":y": {"S": f"{year:04d}#"}})
        return [i["paper_id"]["S"] for i in resp["Items"]]

    def count(self, cat: str) -> dict[str, int]:
        total, pages, last = 0, 0, None
        while True:
            kw = {"ExclusiveStartKey": last} if last else {}
            resp = self.client.query(
                TableName=self.m.TABLE_NAME, IndexName=self.m.GSI_NAME, Select="COUNT",
                KeyConditionExpression="primary_category = :c", ExpressionAttributeValues={":c": {"S": cat}}, **kw)
            total, pages, last = total + int(resp["Count"]), pages + 1, resp.get("LastEvaluatedKey")
            if not last:
                return {"count": total, "pages": pages}

    def update(self, pid: str) -> None:
        self.client.update_item(
            TableName=self.m.TABLE_NAME, Key={"paper_id": {"S": pid}},
            UpdateExpression="SET version_count = version_count + :i, last_indexed_at = :t",
            ExpressionAttributeValues={":i": {"N": "1"}, ":t": {"S": self.m.now_iso()}})

    def reported_size(self) -> dict[str, int]:
        d = self.client.describe_table(TableName=self.m.TABLE_NAME)["Table"]
        return {"table_bytes": int(d.get("TableSizeBytes", 0)),
                "gsi_bytes": sum(int(g.get("IndexSizeBytes", 0)) for g in d.get("GlobalSecondaryIndexes", []))}


# --------------------------------------------------------------- Firestore ---
class FirestoreEngine:
    def __init__(self, _projection: str | None, workers: int):
        import benchmark_firestore as m
        self.m, self.workers = m, workers
        self.client, self.host, self.project = m.make_client()

    def prepare(self, rows: list[dict[str, Any]]) -> list[Any]:
        return [self.m.row_to_firestore_doc(r) for r in rows]

    def load(self, items: list[Any], batch: int, target: str) -> dict[str, Any]:
        original, self.m.COLLECTION_NAME = self.m.COLLECTION_NAME, target
        try:
            return self.m.run_bulk_insert(self.client, items, workers=self.workers, batch_size=batch)[0]
        finally:
            self.m.COLLECTION_NAME = original

    def drop_scratch(self, _target: str) -> None:
        self.m.reset_emulator(self.host, self.project)

    def _col(self) -> Any:
        return self.client.collection(self.m.COLLECTION_NAME)

    def read(self, pid: str) -> bool:
        return self._col().document(pid).get().exists

    def filter(self, cat: str, year: int) -> list[str]:
        f = self.m.FieldFilter
        q = self._col().where(filter=f("primary_category", "==", cat)).where(filter=f("year", ">=", year))
        return [d.id for d in q.order_by("year").limit(FILTER_LIMIT).stream()]

    def count(self, cat: str) -> dict[str, int]:
        q = self._col().where(filter=self.m.FieldFilter("primary_category", "==", cat)).count()
        return {"count": int(q.get()[0][0].value), "pages": 1}

    def update(self, pid: str) -> None:
        self._col().document(pid).update({"version_count": self.m.firestore.Increment(1), "last_indexed_at": self.m.now_iso()})

    def reported_size(self) -> dict[str, int]:
        return {}


# -------------------------------------------------------------------- main ---
def run(args: argparse.Namespace) -> Path:
    cfg = VARIANTS[args.variant]
    df = load_dataset_dataframe(args.dataset, limit=args.limit)
    n_records = len(df)
    plan = build_plan(df, args.block, args.read_ops, args.update_ops, args.filter_ops, args.count_reps)
    rows = df.to_dict(orient="records")
    del df
    gc.collect()

    size_fn = dynamodb_sizes if cfg["engine"] == "dynamodb" else firestore_sizes
    storage_calc = size_fn(rows)

    engine = (DynamoEngine if cfg["engine"] == "dynamodb" else FirestoreEngine)(cfg["projection"], args.workers)
    prepare_one = engine.m.row_to_ddb_item if cfg["engine"] == "dynamodb" else engine.m.row_to_firestore_doc
    for i in range(len(rows)):
        rows[i] = prepare_one(rows[i])
    items = rows
    del rows
    gc.collect()
    print(f"[v2] blok {args.block} | {args.variant} | {len(items):,} record")

    # Pemanasan JVM dan klien, tidak ikut dihitung.
    engine.load(items[: args.warmup], cfg["batch"], "warmup_scratch")
    engine.drop_scratch("warmup_scratch")

    results: dict[str, Any] = {"bulk_insert": engine.load(items, cfg["batch"], engine.m.TABLE_NAME if cfg["engine"] == "dynamodb" else engine.m.COLLECTION_NAME)}
    del items
    gc.collect()
    raw: dict[str, list[float]] = {}
    checks: dict[str, Any] = {}

    if "read" in cfg["ops"]:
        for k in plan["warm_keys"]:
            engine.read(k)
        stats, raw["read_by_key"], out = measure("read_by_key", [lambda k=k: engine.read(k) for k in plan["read_keys"]])
        results["read_by_key"], checks["reads_found"] = stats, int(sum(out))
    if "filter" in cfg["ops"]:
        engine.filter(*plan["filters"][0])
        stats, raw["filter_query"], out = measure("filter_query", [lambda q=q: engine.filter(*q) for q in plan["filters"]])
        results["filter_query"] = stats
        checks["filter_rows"] = int(sum(len(o) for o in out))
        checks["filter_ids_sha256"] = hashlib.sha256(json.dumps(out).encode()).hexdigest()
    if "count" in cfg["ops"]:
        engine.count(plan["count_order"][0])
        stats, raw["aggregation_count"], out = measure("aggregation_count", [lambda c=c: engine.count(c) for c in plan["count_order"]])
        results["aggregation_count"] = stats
        sizes = plan["category_sizes"]
        results["count_by_category"] = [
            {"category": c, "documents": sizes[c], "ms": round(ms, 3), "pages": o["pages"], "correct": o["count"] == sizes[c]}
            for c, ms, o in zip(plan["count_order"], raw["aggregation_count"], out)]
        checks["counts_correct"] = all(r["correct"] for r in results["count_by_category"])
    if "update" in cfg["ops"]:
        for k in plan["warm_keys"]:
            engine.update(k)
        results["partial_update"], raw["partial_update"], _ = measure("partial_update", [lambda k=k: engine.update(k) for k in plan["update_keys"]])

    payload = {
        "variant": args.variant, "block": args.block, "config": cfg, "limit": args.limit,
        "metadata": get_runtime_metadata(cfg["engine"], n_records, 1, args.workers),
        "results": results, "checks": checks,
        "storage_calculated_bytes": storage_calc, "storage_reported_bytes": engine.reported_size(),
        "raw_latencies_ms": {k: [round(x, 4) for x in v] for k, v in raw.items()},
    }
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"block{args.block}_{args.variant}.json"
    path.write_text(json.dumps(payload, indent=1), encoding="utf-8")
    print(f"[v2] tersimpan: {path}")
    return path


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Benchmark v2 - satu varian, satu blok")
    p.add_argument("--variant", required=True, choices=list(VARIANTS))
    p.add_argument("--block", type=int, required=True)
    p.add_argument("--dataset", default="data/arxiv_100k.parquet")
    p.add_argument("--limit", type=int, default=None)
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--warmup", type=int, default=10_000)
    p.add_argument("--read-ops", type=int, default=5_000)
    p.add_argument("--update-ops", type=int, default=5_000)
    p.add_argument("--filter-ops", type=int, default=50)
    p.add_argument("--count-reps", type=int, default=3)
    p.add_argument("--output-dir", default="results/v2/raw")
    run(p.parse_args())
