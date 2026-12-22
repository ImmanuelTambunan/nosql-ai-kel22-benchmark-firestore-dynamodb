"""
Analisis ulang COUNT per kategori dari hasil v1 (tanpa menjalankan benchmark lagi).
File latensi v1 hanya menyimpan urutan kueri, tanpa nama kategori. Urutan itu
dibangun ulang dari seed=42 seperti di benchmark_common.build_workload_plan, lalu
divalidasi: jumlah ke-50 COUNT harus 484.816, sama dengan sum_of_counts di CSV.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RAW = Path("results/raw")
OUT = Path("results/v1_count_per_kategori")


def main() -> None:
    sizes = json.loads((RAW / "dataset_summary.json").read_text(encoding="utf-8"))["category_distribution"]
    cats = sorted(sizes, key=lambda c: -sizes[c])
    rng = np.random.default_rng(42)
    for _ in range(2):  # read_keys dan update_keys
        rng.choice(100_000, size=5_000, replace=False)
    for _ in range(200):  # filter_queries
        rng.integers(0, len(cats))
        rng.integers(0, 5)
    order = [cats[int(rng.integers(0, len(cats)))] for _ in range(50)]
    total = sum(sizes[c] for c in order)
    if total != 484_816:
        raise SystemExit(f"Rekonstruksi gagal: {total} != 484816")

    lat = {d: json.loads((RAW / f"{d}_latencies_last_run.json").read_text(encoding="utf-8"))["aggregation_count"] for d in ("dynamodb", "firestore")}
    df = pd.DataFrame({"kategori": order, "dokumen": [sizes[c] for c in order], **lat})
    tbl = df.groupby(["kategori", "dokumen"]).agg(kueri=("dynamodb", "size"), dynamodb_ms=("dynamodb", "mean"), firestore_ms=("firestore", "mean")).reset_index().sort_values("dokumen")
    OUT.mkdir(parents=True, exist_ok=True)
    tbl.round(1).to_csv(OUT / "count_per_kategori_run3.csv", index=False)
    print(tbl.round(1).to_string(index=False))
    print("Kueri dengan DynamoDB lebih cepat:", int((df.dynamodb < df.firestore).sum()), "dari", len(df))

    plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#666666", "axes.labelcolor": "#666666", "xtick.color": "#666666", "axes.spines.top": False, "axes.spines.right": False})
    fig, ax = plt.subplots(figsize=(7, 4.2))
    for col, color, name in (("dynamodb_ms", "#257de0", "DynamoDB Local (GSI ALL)"), ("firestore_ms", "#f47230", "Firestore Emulator count()")):
        ax.plot(tbl.dokumen, tbl[col], color=color, lw=2, marker="o", ms=6, mec="white", mew=1, label=name)
    ax.set_yscale("log")
    ax.set_yticks([10, 100, 1000, 10000], ["10", "100", "1.000", "10.000"])
    ax.grid(axis="y", color="#e6e6e6", lw=0.8)
    ax.set_axisbelow(True)
    ax.xaxis.set_major_formatter(lambda x, _: f"{x:,.0f}".replace(",", "."))
    ax.set_xlabel("Jumlah dokumen dalam kategori")
    ax.set_ylabel("Latensi COUNT rata-rata (ms, skala log)")
    ax.set_title("DynamoDB lebih cepat untuk kategori kecil, Firestore untuk yang besar", loc="left", fontsize=11, fontweight="bold")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / "fig_count_per_kategori_v1.png", dpi=300, facecolor="white")


if __name__ == "__main__":
    main()
