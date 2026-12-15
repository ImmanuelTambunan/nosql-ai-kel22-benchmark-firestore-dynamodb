"""
Dataset Preparation Script — Kelompok 22 (12S3102 Basis Data Lanjut, IT Del)
===========================================================================
Streams real AI/Computer Science papers from the public HuggingFace mirror of
the Cornell arXiv OAI-PMH metadata snapshot (`librarian-bots/arxiv-metadata-snapshot`,
no Kaggle/HF token required), selects a deterministic subset of N=100,000 records,
and enriches every record with a 384-dimensional float32 dense vector embedding
using `sentence-transformers/all-MiniLM-L6-v2` via ONNX Runtime (`fastembed`).

Output:
  data/arxiv_100k.parquet   — Compact columnar dataset (reproducible across runs)
  data/dataset_summary.json — Exact provenance, category distribution, & size stats

Usage:
  python scripts/prepare_dataset.py --records 100000 --seed 42
  python scripts/prepare_dataset.py --records 1000 --seed 42 --output data/arxiv_1k_test.parquet
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from datasets import load_dataset
from fastembed import TextEmbedding
from tqdm import tqdm

TARGET_CATEGORIES = {
    "cs.AI",
    "cs.LG",
    "cs.CL",
    "cs.CV",
    "cs.IR",
    "cs.DB",
    "cs.NE",
    "cs.RO",
    "cs.SE",
    "cs.DC",
    "cs.CR",
    "cs.HC",
    "stat.ML",
}

YEAR_RE = re.compile(r"(19|20)\d{2}")


def extract_year(row: dict[str, Any]) -> int:
    """Extract publication year robustly from arXiv id, update_date, or versions."""
    paper_id = str(row.get("id") or "").strip()
    # Modern arXiv IDs: YYMM.NNNNN (since April 2007)
    if re.match(r"^\d{4}\.\d{4,5}", paper_id):
        yy = int(paper_id[:2])
        return 2000 + yy if yy <= 30 else 1900 + yy

    versions = row.get("versions")
    if isinstance(versions, list) and versions:
        first_created = str(versions[0].get("created", "")) if isinstance(versions[0], dict) else str(versions[0])
        m = YEAR_RE.search(first_created)
        if m:
            return int(m.group(0))

    update_date = str(row.get("update_date") or "")
    m = YEAR_RE.search(update_date)
    if m:
        return int(m.group(0))
    return 2020


def parse_authors(raw_authors: Any) -> list[str]:
    """Normalize author field into a clean list of up to 10 author names."""
    if isinstance(raw_authors, list):
        names = [str(a).strip() for a in raw_authors if str(a).strip()]
        return names[:10]
    text = str(raw_authors or "").replace("\n", " ").strip()
    if not text:
        return ["Unknown"]
    parts = re.split(r",\s*|\s+and\s+", text)
    names = [p.strip() for p in parts if p.strip()]
    return names[:10] if names else ["Unknown"]


def count_versions(raw_versions: Any) -> int:
    if isinstance(raw_versions, list) and raw_versions:
        return len(raw_versions)
    return 1


def stream_arxiv_records(target_records: int, dataset_name: str) -> list[dict[str, Any]]:
    """Stream CS/AI records from HuggingFace without downloading the full 4GB archive."""
    print(f"[Dataset] Streaming real arXiv records from HuggingFace: {dataset_name}")
    ds = load_dataset(dataset_name, split="train", streaming=True)

    collected: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    pbar = tqdm(total=target_records, desc="Collecting CS/AI papers", unit="rec")
    for row in ds:
        raw_cats = str(row.get("categories") or "").strip()
        if not raw_cats:
            continue
        cat_list = [c.strip() for c in raw_cats.split() if c.strip()]
        primary_cat = cat_list[0]
        if primary_cat not in TARGET_CATEGORIES:
            continue

        paper_id = str(row.get("id") or "").strip()
        if not paper_id or paper_id in seen_ids:
            continue
        # Sanitize slash in old arXiv IDs (e.g. cs/0102003) so Firestore doc IDs are valid
        safe_id = paper_id.replace("/", "_")
        seen_ids.add(paper_id)

        title = " ".join(str(row.get("title") or "").split())[:300]
        abstract = " ".join(str(row.get("abstract") or "").split())[:1000]
        if not title or not abstract:
            continue

        year = extract_year(row)
        authors = parse_authors(row.get("authors"))
        version_count = count_versions(row.get("versions"))

        collected.append(
            {
                "paper_id": safe_id,
                "original_arxiv_id": paper_id,
                "title": title,
                "abstract": abstract,
                "authors": authors,
                "primary_category": primary_cat,
                "categories": cat_list[:5],
                "year": int(year),
                "version_count": int(version_count),
                "abstract_len": int(len(abstract)),
            }
        )
        pbar.update(1)
        if len(collected) >= target_records:
            break

    pbar.close()
    if len(collected) < target_records:
        raise RuntimeError(
            f"Only collected {len(collected)} records from {dataset_name}, expected {target_records}."
        )
    return collected


def compute_embeddings_f32_bytes(
    records: list[dict[str, Any]],
    model_name: str,
    batch_size: int,
    skip_real_embedding: bool,
    seed: int,
) -> list[bytes]:
    """Generate 384-dim float32 embeddings packed as 1,536-byte little-endian buffers."""
    if skip_real_embedding:
        print("[Embedding] Using deterministic normalized float32 vectors (quick dry-run mode)...")
        rng = np.random.default_rng(seed)
        out: list[bytes] = []
        for _ in tqdm(range(len(records)), desc="Generating dry-run vectors", unit="rec"):
            vec = rng.standard_normal(384).astype("<f4")
            norm = np.linalg.norm(vec)
            if norm > 0:
                vec /= norm
            out.append(vec.tobytes())
        return out

    print(f"[Embedding] Loading ONNX model: {model_name} (384-dim float32)")
    embedder = TextEmbedding(model_name=model_name)
    texts = [f"{r['title']}. {r['abstract'][:400]}" for r in records]

    packed_vectors: list[bytes] = []
    with tqdm(total=len(texts), desc="Embedding papers (all-MiniLM-L6-v2)", unit="rec") as pbar:
        for vec in embedder.embed(texts, batch_size=batch_size):
            arr = np.asarray(vec, dtype="<f4")
            packed_vectors.append(arr.tobytes())
            pbar.update(1)

    return packed_vectors


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare 100k arXiv + 384-dim embedding dataset.")
    parser.add_argument("--records", type=int, default=100_000, help="Number of records (default: 100000)")
    parser.add_argument("--seed", type=int, default=42, help="Deterministic shuffle seed (default: 42)")
    parser.add_argument(
        "--hf-dataset",
        type=str,
        default="librarian-bots/arxiv-metadata-snapshot",
        help="Public HuggingFace arXiv dataset identifier",
    )
    parser.add_argument(
        "--embedding-model",
        type=str,
        default="sentence-transformers/all-MiniLM-L6-v2",
        help="FastEmbed ONNX embedding model",
    )
    parser.add_argument("--batch-size", type=int, default=256, help="Embedding inference batch size")
    parser.add_argument(
        "--output",
        type=str,
        default="data/arxiv_100k.parquet",
        help="Output Parquet path",
    )
    parser.add_argument(
        "--dry-run-vectors",
        action="store_true",
        help="Skip neural embedding inference and use deterministic float32 vectors (testing only)",
    )
    args = parser.parse_args()

    t0 = time.perf_counter()
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    records = stream_arxiv_records(args.records, args.hf_dataset)

    # Deterministic shuffle so category/year order is uniformly distributed
    rng = np.random.default_rng(args.seed)
    indices = rng.permutation(len(records))
    records = [records[i] for i in indices]

    embeddings_bytes = compute_embeddings_f32_bytes(
        records=records,
        model_name=args.embedding_model,
        batch_size=args.batch_size,
        skip_real_embedding=args.dry_run_vectors,
        seed=args.seed,
    )

    for rec, emb in zip(records, embeddings_bytes):
        rec["embedding_f32"] = emb
        rec["embedding_dim"] = 384

    df = pd.DataFrame(records)
    df.to_parquet(output_path, index=False, compression="snappy")

    file_size_mb = output_path.stat().st_size / (1024 * 1024)
    sha256 = hashlib.sha256(output_path.read_bytes()).hexdigest()
    elapsed_sec = time.perf_counter() - t0

    cat_dist = dict(Counter(df["primary_category"]).most_common())
    year_min, year_max = int(df["year"].min()), int(df["year"].max())

    summary = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_dataset": args.hf_dataset,
        "embedding_model": "dry-run-deterministic" if args.dry_run_vectors else args.embedding_model,
        "embedding_dim": 384,
        "embedding_bytes_per_record": 384 * 4,
        "num_records": len(df),
        "seed": args.seed,
        "year_range": [year_min, year_max],
        "category_distribution": cat_dist,
        "parquet_path": str(output_path),
        "parquet_size_mb": round(file_size_mb, 2),
        "sha256": sha256,
        "elapsed_seconds": round(elapsed_sec, 2),
    }

    summary_path = output_path.with_name(output_path.stem + "_summary.json")
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("\n=== Dataset Preparation Complete ===")
    print(f"Records        : {len(df):,}")
    print(f"Output Parquet : {output_path} ({file_size_mb:.2f} MB)")
    print(f"Summary JSON   : {summary_path}")
    print(f"Year Range     : {year_min} - {year_max}")
    print(f"Top Categories : {list(cat_dist.items())[:6]}")
    print(f"Elapsed Time   : {elapsed_sec:.2f} s")


if __name__ == "__main__":
    main()
