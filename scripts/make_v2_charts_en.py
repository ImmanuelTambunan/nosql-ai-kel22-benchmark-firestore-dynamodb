"""
Generate English 300-DPI Benchmark v2 charts for the JICSA English Paper
from results/v2/summary/*.csv without altering the Indonesian charts.
"""
from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BLUE, ORANGE, AQUA, INK, MUTED, GRID = "#257de0", "#f47230", "#00b894", "#191919", "#666666", "#e6e6e6"
LABEL_EN = {
    "ddb_all": "DynamoDB (GSI ALL)",
    "ddb_keys": "DynamoDB (GSI KEYS_ONLY)",
    "ddb_nogsi": "DynamoDB (No GSI)",
    "fs_400": "Firestore (Batch 400)",
    "fs_25": "Firestore (Batch 25)",
}
STORAGE_EN = {
    "Firestore, indeks otomatis bawaan": "Firestore (Default Auto-Index)",
    "Firestore, 3 field besar dikecualikan": "Firestore (3 Large Fields Exempt)",
    "DynamoDB, GSI ALL": "DynamoDB (GSI ALL)",
    "DynamoDB, GSI KEYS_ONLY": "DynamoDB (GSI KEYS_ONLY)",
}

plt.rcParams.update({
    "font.size": 10,
    "text.color": INK,
    "axes.edgecolor": MUTED,
    "axes.labelcolor": MUTED,
    "xtick.color": MUTED,
    "ytick.color": INK,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def save(fig, path: Path) -> None:
    fig.tight_layout()
    fig.savefig(path, dpi=300, facecolor="white", bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)


def main() -> None:
    out = Path("results/v2/summary")
    ops = pd.read_csv(out / "operasi.csv")
    cnt = pd.read_csv(out / "count_per_kategori.csv")
    st = pd.read_csv(out / "penyimpanan.csv")

    # 1. Bulk insert time by configuration
    b = ops[ops.operasi == "bulk_insert"].set_index("varian")
    vs = [v for v in ("fs_400", "fs_25", "ddb_nogsi", "ddb_keys", "ddb_all") if v in b.index]
    labels = [LABEL_EN[v] for v in vs]
    vals = [float(b.wall_s[v]) for v in vs]
    errs = [float(b.wall_s_sd[v]) for v in vs]
    colors = [ORANGE if v.startswith("fs") else BLUE for v in vs]

    fig, ax = plt.subplots(figsize=(7.0, 3.6))
    y = np.arange(len(labels))[::-1]
    ax.barh(y, vals, height=0.52, color=colors, xerr=errs, error_kw={"ecolor": INK, "elinewidth": 1.0, "capsize": 3})
    top = max(v + e for v, e in zip(vals, errs))
    for yi, v, e in zip(y, vals, errs):
        ax.text(v + e + top * 0.018, yi, f"{v:.1f} s", va="center", fontsize=9.5)
    ax.set_yticks(y, labels)
    ax.set_xlim(0, top * 1.18)
    ax.set_xlabel("Wall-Clock Time (Seconds, 5-Block Mean ± SD)")
    ax.set_title("Bulk Insert Time (100k Records) by Configuration", loc="left", fontsize=10.5, fontweight="bold")
    save(fig, out / "fig_v2_bulk_insert_en.png")

    # 2. Per-category COUNT latency
    fig, ax = plt.subplots(figsize=(7.0, 4.0))
    for v, color, name in (
        ("ddb_all", BLUE, "DynamoDB (GSI ALL)"),
        ("fs_400", ORANGE, "Firestore count()"),
        ("ddb_keys", AQUA, "DynamoDB (GSI KEYS_ONLY)"),
    ):
        if v in cnt.columns:
            ax.plot(cnt["documents"], cnt[v], color=color, lw=2.0, marker="o", ms=5.5, mec="white", mew=1.0, label=name)
    ax.set_yscale("log")
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.set_xlabel("Documents in Category")
    ax.set_ylabel("COUNT Latency (ms, Log Scale)")
    ax.set_title("Per-Category COUNT Latency Across All 13 arXiv Categories (5-Block Mean)", loc="left", fontsize=10.5, fontweight="bold")
    ax.xaxis.set_major_formatter(lambda x, _: f"{int(x):,}")
    ax.legend(frameon=False)
    save(fig, out / "fig_v2_count_per_kategori_en.png")

    # 3. Formula-calculated Data + Index storage
    lab = [STORAGE_EN.get(k, k) for k in st["konfigurasi"]]
    data = st["data_MiB"].astype(float).tolist()
    idx = st["indeks_MiB"].astype(float).tolist()
    cols = [ORANGE if "Firestore" in s else BLUE for s in lab]

    fig, ax = plt.subplots(figsize=(7.0, 3.2))
    y = np.arange(len(lab))[::-1]
    ax.barh(y, data, height=0.52, color=cols, edgecolor="white", lw=1.4)
    ax.barh(y, idx, left=data, height=0.52, color=cols, alpha=0.45, edgecolor="white", lw=1.4)
    top = max(a + b for a, b in zip(data, idx))
    for yi, a, b in zip(y, data, idx):
        ax.text(a + b + top * 0.015, yi, f"{a + b:.1f} MiB", va="center", fontsize=9.5)
    ax.set_yticks(y, lab)
    ax.set_xlim(0, top * 1.18)
    ax.set_xlabel("Calculated Storage in MiB (Solid = Data, Shaded = Index)")
    ax.set_title("Formula-Calculated Storage: Data + Indexes (100k)", loc="left", fontsize=10.5, fontweight="bold")
    save(fig, out / "fig_v2_penyimpanan_en.png")
    print("Generated 3 English v2 charts in", out)


if __name__ == "__main__":
    main()
