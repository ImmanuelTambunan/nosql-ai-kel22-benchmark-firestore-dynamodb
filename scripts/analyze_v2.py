"""
Analisis Benchmark v2 - Kelompok 22
Membaca results/v2/raw/block*_*.json dan *_mem.txt, lalu menulis tabel CSV/MD dan
grafik. Rasio dihitung berpasangan per blok (rata-rata geometrik, CI 95% Student-t
pada log-rasio). Jika CI memuat 1, perbedaan tidak dinyatakan sebagai keunggulan.
"""
from __future__ import annotations

import argparse
import json
import math
import re
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

BLUE, ORANGE, AQUA, INK, MUTED, GRID = "#257de0", "#f47230", "#00b894", "#191919", "#666666", "#e6e6e6"
LABEL = {"ddb_all": "DynamoDB (GSI ALL)", "ddb_keys": "DynamoDB (GSI KEYS_ONLY)", "ddb_nogsi": "DynamoDB (tanpa GSI)",
         "fs_400": "Firestore (batch 400)", "fs_25": "Firestore (batch 25)"}
MIB = 1024 ** 2
plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.edgecolor": MUTED, "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False})


def ratio_ci(a: list[float], b: list[float]) -> tuple[float, float, float]:
    """Rasio a/b berpasangan."""
    d = np.log(np.asarray(a) / np.asarray(b))
    m = float(d.mean())
    if len(d) < 2:
        return math.exp(m), float("nan"), float("nan")
    h = float(stats.t.ppf(0.975, len(d) - 1) * d.std(ddof=1) / math.sqrt(len(d)))
    return math.exp(m), math.exp(m - h), math.exp(m + h)


def save(fig, path: Path) -> None:
    fig.tight_layout()
    fig.savefig(path, dpi=300, facecolor="white")
    plt.close(fig)


def hbar(path: Path, title: str, labels: list[str], values: list[float], errs, colors: list[str], xlabel: str, fmt: str) -> None:
    fig, ax = plt.subplots(figsize=(7, 0.52 * len(labels) + 1.3))
    y = np.arange(len(labels))[::-1]
    ax.barh(y, values, height=0.5, color=colors, xerr=errs, error_kw={"ecolor": INK, "elinewidth": 1, "capsize": 3})
    top = max(v + e for v, e in zip(values, errs or [0] * len(values)))
    for yi, v, e in zip(y, values, errs or [0] * len(values)):
        ax.text(v + e + top * 0.015, yi, fmt.format(v), va="center")
    ax.set_yticks(y, labels)
    ax.set_xlim(0, top * 1.16)
    ax.set_xlabel(xlabel)
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
    save(fig, path)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--input", default="results/v2/raw")
    args = p.parse_args()
    src = Path(args.input)
    out = src.parent / ("summary_smoke" if src.name == "smoke" else "summary")
    out.mkdir(parents=True, exist_ok=True)

    runs: dict[str, dict[int, dict]] = defaultdict(dict)
    for f in sorted(src.glob("block*_*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        mem = f.with_name(f.stem + "_mem.txt")
        m = re.search(r"peak=(\d+)", mem.read_text(encoding="ascii", errors="ignore")) if mem.exists() else None
        d["peak_bytes"] = int(m.group(1)) if m else None
        runs[d["variant"]][d["block"]] = d
    if not runs:
        raise SystemExit(f"Tidak ada hasil di {src}")

    # 1. Ringkasan operasi
    rows = []
    for v, blocks in runs.items():
        for op in ("bulk_insert", "read_by_key", "filter_query", "aggregation_count", "partial_update"):
            vals = [b["results"][op] for b in blocks.values() if op in b["results"]]
            if vals:
                row = {"operasi": op, "varian": v, "blok": len(vals)}
                for k, n in (("throughput_ops_per_sec", "ops_s"), ("latency_mean_ms", "mean_ms"), ("latency_p50_ms", "p50_ms"),
                             ("latency_p95_ms", "p95_ms"), ("latency_p99_ms", "p99_ms"), ("total_wall_seconds", "wall_s")):
                    x = [r[k] for r in vals]
                    row[n], row[n + "_sd"] = round(np.mean(x), 3), round(np.std(x, ddof=1), 3) if len(x) > 1 else 0.0
                rows.append(row)
    ops = pd.DataFrame(rows).sort_values(["operasi", "varian"])
    ops.to_csv(out / "operasi.csv", index=False)

    # 2. Rasio berpasangan
    def paired(op: str, key: str, a: str, b: str):
        common = sorted(set(runs[a]) & set(runs[b]))
        return ([runs[v][k]["results"][op][key] for k in common] for v in (a, b)) if common else None

    comps = [("Bulk insert: konfigurasi awal", "bulk_insert", "total_wall_seconds", "ddb_all", "fs_400"),
             ("Bulk insert: batch sama (25), DynamoDB dengan GSI ALL", "bulk_insert", "total_wall_seconds", "ddb_all", "fs_25"),
             ("Bulk insert: batch sama (25), DynamoDB tanpa GSI", "bulk_insert", "total_wall_seconds", "ddb_nogsi", "fs_25"),
             ("Bulk insert: biaya GSI ALL", "bulk_insert", "total_wall_seconds", "ddb_all", "ddb_nogsi"),
             ("Bulk insert: efek batch 25 vs 400 di Firestore", "bulk_insert", "total_wall_seconds", "fs_25", "fs_400"),
             ("Read by key", "read_by_key", "latency_mean_ms", "ddb_all", "fs_400"),
             ("Partial update", "partial_update", "latency_mean_ms", "ddb_all", "fs_400"),
             ("Filter query", "filter_query", "latency_mean_ms", "ddb_all", "fs_400"),
             ("COUNT: GSI ALL vs KEYS_ONLY", "aggregation_count", "latency_mean_ms", "ddb_all", "ddb_keys")]
    rat = []
    for name, op, key, a, b in comps:
        pr = paired(op, key, a, b) if a in runs and b in runs else None
        if pr:
            r, lo, hi = ratio_ci(*pr)
            verdict = "blok kurang dari 2" if math.isnan(lo) else "tidak meyakinkan (CI memuat 1)" if lo <= 1 <= hi else f"{LABEL[b] if r > 1 else LABEL[a]} lebih cepat"
            rat.append({"perbandingan": name, "rasio_waktu": f"{LABEL[a]} / {LABEL[b]}", "rasio": round(r, 3), "ci95_bawah": round(lo, 3), "ci95_atas": round(hi, 3), "simpulan": verdict})
    ratios = pd.DataFrame(rat)
    ratios.to_csv(out / "rasio.csv", index=False)

    # 3. COUNT per kategori
    cnt = []
    for v in ("ddb_all", "ddb_keys", "fs_400"):
        for b in runs.get(v, {}).values():
            cnt += [{"varian": v, "blok": b["block"], **c} for c in b["results"]["count_by_category"]]
    count_tbl = None
    if cnt:
        c = pd.DataFrame(cnt)
        # Median ulangan dalam blok dulu, baru rata-rata antar-blok (blok = unit ulangan).
        c = c.groupby(["varian", "category", "documents", "blok"])["ms"].median().groupby(["varian", "category", "documents"]).mean().reset_index()
        count_tbl = c.pivot(index=["category", "documents"], columns="varian", values="ms").reset_index().sort_values("documents")
        count_tbl.round(2).to_csv(out / "count_per_kategori.csv", index=False)
        fig, ax = plt.subplots(figsize=(7, 4.2))
        for v, color in (("ddb_all", BLUE), ("fs_400", ORANGE), ("ddb_keys", AQUA)):
            if v in count_tbl:
                name = "Firestore count()" if v == "fs_400" else LABEL[v]
                ax.plot(count_tbl["documents"], count_tbl[v], color=color, lw=2, marker="o", ms=6, mec="white", mew=1, label=name)
        ax.set_yscale("log")
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        ax.set_xlabel("Jumlah dokumen dalam kategori")
        ax.set_ylabel("Latensi COUNT (ms, skala log)")
        ax.set_title("Latensi COUNT menurut ukuran kategori", loc="left", fontsize=11, fontweight="bold")
        ax.xaxis.set_major_formatter(lambda x, _: f"{x:,.0f}".replace(",", "."))
        ax.legend(frameon=False)
        save(fig, out / "fig_v2_count_per_kategori.png")

    # 4. Penyimpanan data + indeks
    st, lab, data, idx, cols = [], [], [], [], []
    def add(name: str, d: int, i: int, color: str) -> None:
        st.append({"konfigurasi": name, "data_MiB": round(d / MIB, 1), "indeks_MiB": round(i / MIB, 1), "total_MiB": round((d + i) / MIB, 1)})
        lab.append(name); data.append(d / MIB); idx.append(i / MIB); cols.append(color)
    dd = next((b["storage_calculated_bytes"] for v in ("ddb_all", "ddb_keys", "ddb_nogsi") for b in runs.get(v, {}).values()), None)
    fs = next((b["storage_calculated_bytes"] for v in ("fs_400", "fs_25") for b in runs.get(v, {}).values()), None)
    if fs:
        add("Firestore, indeks otomatis bawaan", fs["data"], fs["index_default"], ORANGE)
        add("Firestore, 3 field besar dikecualikan", fs["data"], fs["index_exempt"], ORANGE)
    if dd:
        add("DynamoDB, GSI ALL", dd["data"], dd["index_all"], BLUE)
        add("DynamoDB, GSI KEYS_ONLY", dd["data"], dd["index_keys_only"], BLUE)
    storage = pd.DataFrame(st)
    storage.to_csv(out / "penyimpanan.csv", index=False)
    fig, ax = plt.subplots(figsize=(7, 3.3))
    y = np.arange(len(lab))[::-1]
    ax.barh(y, data, height=0.5, color=cols, edgecolor="white", lw=1.5)
    ax.barh(y, idx, left=data, height=0.5, color=cols, alpha=0.45, edgecolor="white", lw=1.5)
    top = max(a + b for a, b in zip(data, idx))
    for yi, a, b in zip(y, data, idx):
        ax.text(a + b + top * 0.015, yi, f"{a + b:.0f}", va="center")
    ax.set_yticks(y, lab)
    ax.set_xlim(0, top * 1.12)
    ax.set_xlabel("MiB hasil hitung (warna penuh = data, warna muda = indeks)")
    ax.set_title("Penyimpanan data dan indeks", loc="left", fontsize=11, fontweight="bold")
    save(fig, out / "fig_v2_penyimpanan.png")

    # 5. Memori puncak dan bulk insert
    memrows = []
    for v, blocks in runs.items():
        x = [b["peak_bytes"] / 1024 ** 3 for b in blocks.values() if b["peak_bytes"]]
        if x:
            memrows.append({"varian": v, "blok": len(x), "peak_GiB": round(np.mean(x), 3), "sd": round(np.std(x, ddof=1), 3) if len(x) > 1 else 0.0})
    mem = pd.DataFrame(memrows)
    mem.to_csv(out / "memori_puncak.csv", index=False)
    b = ops[ops.operasi == "bulk_insert"].set_index("varian")
    vs = [v for v in ("fs_400", "fs_25", "ddb_nogsi", "ddb_keys", "ddb_all") if v in b.index]
    hbar(out / "fig_v2_bulk_insert.png", "Waktu bulk insert menurut konfigurasi", [LABEL[v] for v in vs], [b.wall_s[v] for v in vs],
         [b.wall_s_sd[v] for v in vs], [ORANGE if v.startswith("fs") else BLUE for v in vs], "Detik (rata-rata dan simpangan baku antar-blok)", "{:.1f}")

    # 6. Pemeriksaan kebenaran
    checks = []
    for blk in sorted(set(runs.get("ddb_all", {})) & set(runs.get("fs_400", {}))):
        x, z = runs["ddb_all"][blk]["checks"], runs["fs_400"][blk]["checks"]
        checks.append({"blok": blk, "id_filter_identik": x["filter_ids_sha256"] == z["filter_ids_sha256"], "count_benar_ddb": x["counts_correct"],
                       "count_benar_fs": z["counts_correct"], "read_ddb": x["reads_found"], "read_fs": z["reads_found"]})
    chk = pd.DataFrame(checks)
    chk.to_csv(out / "pemeriksaan.csv", index=False)

    parts = [("Ringkasan operasi (mean dan SD antar-blok)", ops), ("Rasio berpasangan dengan CI 95%", ratios), ("COUNT per kategori (ms)", None if count_tbl is None else count_tbl.round(1)),
             ("Penyimpanan data + indeks (hasil hitung)", storage), ("Memori puncak container (cgroup memory.peak)", mem), ("Pemeriksaan kebenaran", chk)]
    md = ["# Ringkasan Benchmark v2", ""]
    for t, d in parts:
        if d is not None and len(d):
            md += [f"## {t}", "", "| " + " | ".join(map(str, d.columns)) + " |", "|" + " --- |" * len(d.columns)]
            md += ["| " + " | ".join(map(str, r)) + " |" for r in d.itertuples(index=False)] + [""]
    (out / "ringkasan_v2.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
