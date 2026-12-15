"""
Publication-Grade 300 DPI Hybrid AI Architecture Diagram Generator — Kelompok 22
================================================================================
Generates `results/charts/fig5_hybrid_ai_architecture.png` (300 DPI) illustrating
the recommended polyglot persistence architecture for the Case Study:
"Real-Time Collaborative AI Research Copilot (Multi-Agent RAG + Feature Store)".

Usage:
  python scripts/generate_architecture_diagram.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.patches as patches
import matplotlib.pyplot as plt


def draw_box(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    subtitle: str,
    facecolor: str,
    edgecolor: str,
    title_color: str = "#111827",
) -> None:
    box = patches.FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.015,rounding_size=0.02",
        facecolor=facecolor,
        edgecolor=edgecolor,
        linewidth=1.6,
    )
    ax.add_patch(box)
    ax.text(
        x + w / 2,
        y + h * 0.66,
        title,
        ha="center",
        va="center",
        fontsize=9.5,
        fontweight="bold",
        color=title_color,
    )
    ax.text(
        x + w / 2,
        y + h * 0.30,
        subtitle,
        ha="center",
        va="center",
        fontsize=7.8,
        color="#374151",
    )


def draw_arrow(
    ax: plt.Axes,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    label: str = "",
    rad: float = 0.0,
    both: bool = True,
) -> None:
    style = "<->" if both else "->"
    ax.annotate(
        "",
        xy=(x2, y2),
        xytext=(x1, y1),
        arrowprops=dict(
            arrowstyle=style,
            color="#374151",
            lw=1.3,
            connectionstyle=f"arc3,rad={rad}",
        ),
    )
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(
            mx,
            my + 0.022,
            label,
            ha="center",
            va="center",
            fontsize=7.2,
            color="#1F2937",
            bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.88),
        )


def main() -> None:
    out_path = Path("results/charts/fig5_hybrid_ai_architecture.png")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(11.5, 6.2), dpi=300)
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 1.0)
    ax.axis("off")

    ax.text(
        0.5,
        0.96,
        "Polyglot Persistence Architecture: Real-Time Collaborative AI Research Copilot",
        ha="center",
        va="center",
        fontsize=12.5,
        fontweight="bold",
        color="#0F172A",
    )
    ax.text(
        0.5,
        0.915,
        "Complementary Roles of Firebase Firestore, Amazon DynamoDB, and Specialized AI Datastores",
        ha="center",
        va="center",
        fontsize=9,
        color="#475569",
    )

    # Client Layer
    draw_box(
        ax, 0.03, 0.43, 0.19, 0.20,
        "Researchers\n(Web / Mobile)",
        "Live Co-Annotation,\nChat UI & Offline Cache",
        facecolor="#F1F5F9", edgecolor="#475569",
    )

    # Orchestrator Layer
    draw_box(
        ax, 0.30, 0.41, 0.23, 0.24,
        "Multi-Agent RAG\nOrchestrator",
        "Planner, Retriever,\nRe-Ranker & LLM API\n(Python / LangGraph)",
        facecolor="#EEF2FF", edgecolor="#4F46E5", title_color="#312E81",
    )

    # Firebase Firestore Group
    fs_group = patches.FancyBboxPatch(
        (0.60, 0.67), 0.37, 0.20,
        boxstyle="round,pad=0.015,rounding_size=0.02",
        facecolor="#FFF8E1", edgecolor="#FF8F00", linewidth=1.8, linestyle="--",
    )
    ax.add_patch(fs_group)
    ax.text(0.785, 0.85, "Firebase Firestore (Document & Live Sync)", ha="center", va="center", fontsize=8.8, fontweight="bold", color="#E65100")
    draw_box(
        ax, 0.62, 0.695, 0.33, 0.125,
        "Workspace, Live Chat & Metadata",
        "onSnapshot real-time sync | 1 MiB flexible docs\nServer-side count() | Team-level Vector Search",
        facecolor="#FFFFFF", edgecolor="#FB8C00",
    )

    # Amazon DynamoDB Group
    ddb_group = patches.FancyBboxPatch(
        (0.60, 0.34), 0.37, 0.28,
        boxstyle="round,pad=0.015,rounding_size=0.02",
        facecolor="#E3F2FD", edgecolor="#1565C0", linewidth=1.8, linestyle="--",
    )
    ax.add_patch(ddb_group)
    ax.text(0.785, 0.60, "Amazon DynamoDB (Low-Latency KV & Streams)", ha="center", va="center", fontsize=8.8, fontweight="bold", color="#0D47A1")
    draw_box(
        ax, 0.62, 0.475, 0.33, 0.095,
        "Online Feature Store & Inference Cache",
        "Single-digit ms GetItem | Tunable Read | DAX option",
        facecolor="#FFFFFF", edgecolor="#1976D2",
    )
    draw_box(
        ax, 0.62, 0.36, 0.33, 0.095,
        "Agent Checkpoints, Session Memory & Logs",
        "PK=session_id, SK=ts | Free TTL | DynamoDB Streams",
        facecolor="#FFFFFF", edgecolor="#1976D2",
    )

    # Specialized AI Datastores Group
    sp_group = patches.FancyBboxPatch(
        (0.60, 0.05), 0.37, 0.24,
        boxstyle="round,pad=0.015,rounding_size=0.02",
        facecolor="#ECFDF5", edgecolor="#059669", linewidth=1.6, linestyle="--",
    )
    ax.add_patch(sp_group)
    ax.text(0.785, 0.27, "Specialized AI Companion Stores", ha="center", va="center", fontsize=8.8, fontweight="bold", color="#065F46")
    draw_box(
        ax, 0.62, 0.16, 0.155, 0.085,
        "Vector DBMS",
        "Qdrant / Milvus\nHNSW 100k+ arXiv",
        facecolor="#FFFFFF", edgecolor="#10B981",
    )
    draw_box(
        ax, 0.795, 0.16, 0.155, 0.085,
        "Graph DB",
        "Neo4j\nMulti-Hop GraphRAG",
        facecolor="#FFFFFF", edgecolor="#10B981",
    )
    draw_box(
        ax, 0.62, 0.065, 0.33, 0.075,
        "Object Storage (Amazon S3 / GCS)",
        "Raw arXiv Full PDFs & Offline Training Snapshots",
        facecolor="#FFFFFF", edgecolor="#10B981",
    )

    # Arrows
    draw_arrow(ax, 0.22, 0.53, 0.30, 0.53, "Prompts /\nResponses")
    draw_arrow(ax, 0.125, 0.63, 0.60, 0.76, "Real-time onSnapshot & Offline Sync", rad=-0.16)
    draw_arrow(ax, 0.53, 0.59, 0.62, 0.74, "Metadata &\nTeam Notes")
    draw_arrow(ax, 0.53, 0.53, 0.62, 0.52, "Features /\nCache")
    draw_arrow(ax, 0.53, 0.47, 0.62, 0.41, "Checkpoints /\nLogs")
    draw_arrow(ax, 0.45, 0.41, 0.62, 0.20, "ANN Retrieval &\nCitation Graph", rad=0.14)

    fig.tight_layout()
    fig.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved 300 DPI architecture diagram to: {out_path}")


if __name__ == "__main__":
    main()
