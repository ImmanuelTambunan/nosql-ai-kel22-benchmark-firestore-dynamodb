"""
Dataset Preparation Script — Kelompok 22 (12S3102 Basis Data Lanjut, IT Del)
===========================================================================
Streams real AI/Computer Science papers from the public HuggingFace mirror of
the Cornell arXiv OAI-PMH metadata snapshot (`librarian-bots/arxiv-metadata-snapshot`,
no Kaggle/HF token required), selects a deterministic subset of N=100,000 records,
and enriches every record with a 384-dimensional float32 dense vector embedding
using `sentence-transformers/all-MiniLM-L6-v2` via ONNX Runtime (`fastembed`).

Crash-proof & resumable design:
  - Stage 1 saves shuffled metadata to `<output>_meta.parquet` (skips if cached).
  - Stage 2 computes embeddings in 10,000-record chunks with controlled memory
    (threads=4, batch_size=64) and saves `.npy` checkpoints under `data/.emb_chunks/`.
  - Stage 3 merges everything into `data/arxiv_100k.parquet` + summary JSON.

Usage:
  python scripts/prepare_dataset.py --records 100000 --seed 42
"""

from __future__ import annotations

import argparse
import gc
import hashlib
import json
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


def stream_arxiv_records(target_records: int, dataset_name: str, seed: int) -> pd.DataFrame:
    """Stream CS/AI records from HuggingFace without downloading the full 4GB archive."""
    print(f"[Stage 1] Streaming real arXiv records from HuggingFace: {dataset_name}")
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

    rng = np.random.default_rng(seed)
    indices = rng.permutation(len(collected))
    shuffled = [collected[int(i)] for i in indices]
    return pd.DataFrame(shuffled)


def compute_chunked_embeddings(
    df: pd.DataFrame,
    model_name: str,
    batch_size: int,
    threads: int,
    chunk_size: int,
    cache_dir: Path,
    chunks_dir: Path,
    skip_real_embedding: bool,
    seed: int,
) -> list[bytes]:
    """Compute 384-dim float32 embeddings in resumable chunks with bounded memory."""
    n = len(df)
    if skip_real_embedding:
        print("[Stage 2] Using deterministic normalized float32 vectors (dry-run mode)...")
        rng = np.random.default_rng(seed)
        out: list[bytes] = []
        for _ in tqdm(range(n), desc="Generating dry-run vectors", unit="rec"):
            vec = rng.standard_normal(384).astype("<f4")
            norm = np.linalg.norm(vec)
            if norm > 0:
                vec /= norm
            out.append(vec.tobytes())
        return out

    cache_dir.mkdir(parents=True, exist_ok=True)
    chunks_dir.mkdir(parents=True, exist_ok=True)

    print(f"[Stage 2] Loading ONNX model: {model_name} (threads={threads}, batch_size={batch_size})")
    embedder = TextEmbedding(model_name=model_name, cache_dir=str(cache_dir), threads=threads)

    titles = df["title"].tolist()
    abstracts = df["abstract"].tolist()

    num_chunks = (n + chunk_size - 1) // chunk_size
    for c_idx in range(num_chunks):
        start = c_idx * chunk_size
        end = min(start + chunk_size, n)
        chunk_file = chunks_dir / f"chunk_{c_idx:03d}_{start}_{end}.npy"

        if chunk_file.exists():
            arr = np.load(chunk_file)
            if arr.shape == (end - start, 384):
                print(f"  [Chunk {c_idx+1}/{num_chunks}] Resuming cached {chunk_file.name}")
                continue

        chunk_texts = [f"{titles[i]}. {abstracts[i][:280]}" for i in range(start, end)]
        vecs = np.empty((end - start, 384), dtype="<f4")
        t_c = time.perf_counter()
        with tqdm(
            total=len(chunk_texts),
            desc=f"Chunk {c_idx+1}/{num_chunks} ({start:,}-{end:,})",
            unit="rec",
        ) as pbar:
            for j, vec in enumerate(embedder.embed(chunk_texts, batch_size=batch_size)):
                vecs[j] = np.asarray(vec, dtype="<f4")
                pbar.update(1)
        np.save(chunk_file, vecs)
        dt = time.perf_counter() - t_c
        print(f"  [Chunk {c_idx+1}/{num_chunks}] Saved {chunk_file.name} in {dt:.1f}s ({len(chunk_texts)/dt:.1f} rec/s)")
        del vecs, chunk_texts
        gc.collect()

    print("[Stage 3] Packing all embedding chunks into float32 byte buffers...")
    packed_vectors: list[bytes] = []
    for c_idx in range(num_chunks):
        start = c_idx * chunk_size
        end = min(start + chunk_size, n)
        chunk_file = chunks_dir / f"chunk_{c_idx:03d}_{start}_{end}.npy"
        arr = np.load(chunk_file).astype("<f4", copy=False)
        for row_vec in arr:
            packed_vectors.append(row_vec.tobytes())
        del arr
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
    parser.add_argument("--batch-size", type=int, default=64, help="Embedding inference batch size")
    parser.add_argument("--threads", type=int, default=4, help="ONNX Runtime CPU threads")
    parser.add_argument("--chunk-size", type=int, default=10_000, help="Checkpoint chunk size")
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
    meta_path = output_path.with_name(output_path.stem + "_meta.parquet")

    if meta_path.exists():
        df = pd.read_parquet(meta_path)
        if len(df) == args.records:
            print(f"[Stage 1] Loaded cached metadata checkpoint: {meta_path} ({len(df):,} records)")
        else:
            df = stream_arxiv_records(args.records, args.hf_dataset, args.seed)
            df.to_parquet(meta_path, index=False, compression="snappy")
    else:
        df = stream_arxiv_records(args.records, args.hf_dataset, args.seed)
        df.to_parquet(meta_path, index=False, compression="snappy")
        print(f"[Stage 1] Saved metadata checkpoint: {meta_path}")

    cache_dir = output_path.parent / ".fastembed_cache"
    chunks_dir = output_path.parent / f".emb_chunks_{args.records}"

    embeddings_bytes = compute_chunked_embeddings(
        df=df,
        model_name=args.embedding_model,
        batch_size=args.batch_size,
        threads=args.threads,
        chunk_size=args.chunk_size,
        cache_dir=cache_dir,
        chunks_dir=chunks_dir,
        skip_real_embedding=args.dry_run_vectors,
        seed=args.seed,
    )

    df["embedding_f32"] = embeddings_bytes
    df["embedding_dim"] = 384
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
