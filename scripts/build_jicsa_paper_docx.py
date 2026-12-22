"""
Builder for Deliverable 2: BDL_Kelompok22_PaperJICSA.docx (v2-ready & Audited)
==============================================================================
Clones `Template_JICSA_english.docx` preserving 100% of official journal headers,
footers, logos, margins, and embedded `Palatino Linotype` fonts.

Incorporates ALL corrections from Lembar Koreksi (Sections A, B, D, E):
  - Amazon DynamoDB Vector Search GA (Aug 5, 2026, SearchVectors) -> updated RAG score/case study
  - Cloud Firestore Enterprise Pipelines GA (Apr 2026: JOIN subqueries; public preview full-text)
  - Firestore 500-write limit removed (March 2023); 10 MiB request limit remains; 400 = script choice
  - Ferreira et al. (2025) accurately scoped to Cassandra, MongoDB, and Redis
  - Semma et al. (2023) 5 authors + client/Cloud Function summary document optimization
  - Kot & Smolka (2023) exact single-record ranges (92-122 ms read, 77-128 ms update, 95-181 ms create)
  - Elhemali et al. (2022) exact "low single-digit ms average for 1 KB items server-side"
  - COUNT per-category crossover analysis (DynamoDB faster on 24/50 queries; crossover 5,432-9,381 docs)
  - Full 7-point Threats to Validity & Limitations (Section 5.4)
  - Honest Generative AI Disclosure naming both Antigravity/Gemini and Claude audit/v2 scripts
  - Automatically integrates Benchmark v2 (`results/v2/summary/`) when present while keeping 10-15 pages!

Usage:
  PYTHONPATH=/workspace/data/.pydeps python scripts/build_jicsa_paper_docx.py \
      --template /parent/Template_JICSA_english.docx --repo-root /workspace \
      --out /workspace/results/BDL_Kelompok22_PaperJICSA.docx --body-pt 12.0
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

FONT_NAME = "Palatino Linotype"
DARK = RGBColor(0x11, 0x18, 0x27)


def set_cell_margins(cell: Any, top: int = 45, bottom: int = 45, left: int = 65, right: int = 65) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_jicsa_table_borders(table: Any) -> None:
    table._tbl.tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="10" w:space="0" w:color="000000"/>'
            f'<w:bottom w:val="single" w:sz="10" w:space="0" w:color="000000"/>'
            f'<w:insideH w:val="none"/><w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>'
            f'</w:tblBorders>'
        )
    )


def set_row_bottom_border(row: Any, sz: int = 6) -> None:
    for cell in row.cells:
        cell._tc.get_or_add_tcPr().append(
            parse_xml(f'<w:tcBorders {nsdecls("w")}><w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="000000"/></w:tcBorders>')
        )


def set_repeat_header(row: Any) -> None:
    row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))


def prevent_row_split(row: Any) -> None:
    row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))


def clear_paragraph(p: Any) -> None:
    for r in list(p.runs):
        r._r.getparent().remove(r._r)


def add_run_styled(
    p: Any,
    text: str,
    size_pt: float = 12.0,
    bold: bool = False,
    italic: bool = False,
    superscript: bool = False,
    color: RGBColor = DARK,
) -> Any:
    r = p.add_run(text)
    r.font.name = FONT_NAME
    r.font.size = Pt(size_pt)
    r.font.bold = bold
    r.font.italic = italic
    r.font.superscript = superscript
    r.font.color.rgb = color
    return r


def add_section_heading(doc: Document, title: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2.5)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.keep_with_next = True
    add_run_styled(p, title, size_pt=12.0, bold=True)


def add_subsection_heading(doc: Document, title: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(1.8)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.keep_with_next = True
    add_run_styled(p, title, size_pt=11.5, bold=True)


def add_body_p(doc: Document, text: str, bold_prefix: str | None = None, size_pt: float = 12.0) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3.0)
    if bold_prefix:
        add_run_styled(p, bold_prefix, size_pt=size_pt, bold=True)
    add_run_styled(p, text, size_pt=size_pt)


def add_bullet_p(doc: Document, text: str, bold_prefix: str | None = None, size_pt: float = 12.0) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(0.55)
    p.paragraph_format.first_line_indent = Cm(-0.32)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2.0)
    add_run_styled(p, "•  ", size_pt=size_pt, bold=True)
    if bold_prefix:
        add_run_styled(p, bold_prefix, size_pt=size_pt, bold=True)
    add_run_styled(p, text, size_pt=size_pt)


def add_jicsa_table(
    doc: Document,
    caption: str,
    headers: list[str],
    rows: list[list[str]],
    col_widths_cm: list[float] | None = None,
    font_size_pt: float = 8.4,
    right_align_cols: set[int] | None = None,
) -> None:
    p_cap = doc.add_paragraph()
    p_cap.paragraph_format.space_before = Pt(5.5)
    p_cap.paragraph_format.space_after = Pt(2.5)
    p_cap.paragraph_format.line_spacing = 1.0
    p_cap.paragraph_format.keep_with_next = True
    if "  " in caption:
        lbl, rest = caption.split("  ", 1)
        add_run_styled(p_cap, lbl + "  ", size_pt=9.5, bold=True)
        add_run_styled(p_cap, rest, size_pt=9.5, bold=False)
    else:
        add_run_styled(p_cap, caption, size_pt=9.5, bold=True)

    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_jicsa_table_borders(tbl)

    hdr_row = tbl.rows[0]
    set_repeat_header(hdr_row)
    prevent_row_split(hdr_row)
    set_row_bottom_border(hdr_row, sz=6)
    for j, h in enumerate(headers):
        cell = hdr_row.cells[j]
        set_cell_margins(cell, top=42, bottom=42, left=55, right=55)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if (right_align_cols and j in right_align_cols) else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_after = Pt(0)
        add_run_styled(p, h, size_pt=font_size_pt, bold=True)

    for row_vals in rows:
        row = tbl.rows[rows.index(row_vals) + 1]
        prevent_row_split(row)
        for j, val in enumerate(row_vals):
            cell = row.cells[j]
            set_cell_margins(cell, top=34, bottom=34, left=55, right=55)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if (right_align_cols and j in right_align_cols) else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.02
            p.paragraph_format.space_after = Pt(0)
            add_run_styled(p, str(val), size_pt=font_size_pt, bold=(j == 0))

    if col_widths_cm:
        for row in tbl.rows:
            for j, w in enumerate(col_widths_cm):
                row.cells[j].width = Cm(w)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(2.5)
    sp.paragraph_format.line_spacing = 1.0


def add_jicsa_figure(doc: Document, img_path: Path, caption: str, width_inches: float = 5.2) -> None:
    if not img_path.exists():
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(3.5)
    p_img.paragraph_format.space_after = Pt(1.5)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Inches(width_inches))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(4.5)
    p_cap.paragraph_format.line_spacing = 1.0
    if "  " in caption:
        lbl, rest = caption.split("  ", 1)
        add_run_styled(p_cap, lbl + "  ", size_pt=9.5, bold=True)
        add_run_styled(p_cap, rest, size_pt=9.5, bold=False)
    else:
        add_run_styled(p_cap, caption, size_pt=9.5)


def add_apa_ref(doc: Document, parts: tuple[str, str, str]) -> None:
    prefix, italic_part, suffix = parts
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.left_indent = Cm(0.85)
    p.paragraph_format.first_line_indent = Cm(-0.85)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(1.8)
    for txt, is_ital in ((prefix, False), (italic_part, True), (suffix, False)):
        if txt:
            add_run_styled(p, txt, size_pt=8.7, italic=is_ital)


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def load_csv_rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def build_paper(template_path: Path, repo_root: Path, out_path: Path, body_pt: float = 12.0) -> None:
    raw_dir = repo_root / "results" / "raw"
    charts_dir = repo_root / "results" / "charts"
    v1_cnt_dir = repo_root / "results" / "v1_count_per_kategori"
    v2_sum_dir = repo_root / "results" / "v2" / "summary"

    ddb = load_json(raw_dir / "dynamodb_summary.json")
    fs = load_json(raw_dir / "firestore_summary.json")
    ds = load_json(raw_dir / "dataset_summary.json")
    env = load_json(raw_dir / "environment_specs.json")

    has_v2 = (v2_sum_dir / "operasi.csv").exists() and (v2_sum_dir / "rasio.csv").exists()
    v2_ops = load_csv_rows(v2_sum_dir / "operasi.csv") if has_v2 else []
    v2_ratios = load_csv_rows(v2_sum_dir / "rasio.csv") if has_v2 else []
    v2_storage = load_csv_rows(v2_sum_dir / "penyimpanan.csv") if has_v2 else []
    v2_mem = load_csv_rows(v2_sum_dir / "memori_puncak.csv") if has_v2 else []
    v2_chk = load_csv_rows(v2_sum_dir / "pemeriksaan.csv") if has_v2 else []

    ddb_agg = {r["operation"]: r for r in ddb["aggregated"]}
    fs_agg = {r["operation"]: r for r in fs["aggregated"]}

    doc = Document(str(template_path))
    body = doc.element.body
    for child in list(body)[7:]:
        if not child.tag.endswith("sectPr"):
            body.remove(child)

    # Title, Authors, Affiliation, Corresponding Author, DOI
    p_title = doc.paragraphs[0]
    clear_paragraph(p_title)
    add_run_styled(
        p_title,
        "Comparative Architectural Analysis and Empirical Benchmarking of Serverless NoSQL Databases (Firebase Firestore and Amazon DynamoDB) for Modern AI Workloads",
        size_pt=16.0,
        bold=True,
    )

    p_auth = doc.paragraphs[1]
    clear_paragraph(p_auth)
    add_run_styled(p_auth, "Immanuel Alexander Tambunan", size_pt=12.0, bold=True)
    add_run_styled(p_auth, "1*", size_pt=12.0, bold=True, superscript=True)
    add_run_styled(p_auth, ", Choqy Pananda Sirait", size_pt=12.0, bold=True)
    add_run_styled(p_auth, "1", size_pt=12.0, bold=True, superscript=True)

    aff_tbl = doc.tables[0]
    if len(aff_tbl.rows) > 1:
        aff_tbl._tbl.remove(aff_tbl.rows[1]._tr)
    clear_paragraph(aff_tbl.rows[0].cells[0].paragraphs[0])
    add_run_styled(aff_tbl.rows[0].cells[0].paragraphs[0], "1", size_pt=9.5, superscript=True)
    c1 = aff_tbl.rows[0].cells[1]
    clear_paragraph(c1.paragraphs[0])
    add_run_styled(c1.paragraphs[0], "Faculty of Informatics and Electrical Engineering (FITE), Institut Teknologi Del,", size_pt=9.5)
    if len(c1.paragraphs) > 1:
        clear_paragraph(c1.paragraphs[1])
        add_run_styled(c1.paragraphs[1], "Jl. Sisingamangaraja, Sitoluama, Laguboti, Toba, 22381, INDONESIA", size_pt=9.5)

    for p in doc.paragraphs:
        txt = p.text.strip()
        if txt.startswith("*Corresponding Author"):
            clear_paragraph(p)
            add_run_styled(p, "*Corresponding Author: ", size_pt=9.5, italic=True)
            add_run_styled(p, "nuelimmanuel29@gmail.com", size_pt=9.5)
        elif txt.startswith("DOI:"):
            clear_paragraph(p)
            add_run_styled(p, "DOI: https://doi.org/10.30880/jicsa.2026.00.00.000", size_pt=9.5)

    info_tbl = doc.tables[1]
    dates_cell = info_tbl.rows[1].cells[0]
    for idx, line in enumerate(("Received: 23 December 2026", "Revised: -", "Accepted: -", "Available online: -")):
        if idx < len(dates_cell.paragraphs):
            clear_paragraph(dates_cell.paragraphs[idx])
            add_run_styled(dates_cell.paragraphs[idx], line, size_pt=9.0)

    abs_text = (
        "Modern artificial intelligence (AI) stacks combine heterogeneous workloads spanning semi-structured metadata "
        "catalogs, dense vector embeddings, low-latency online feature stores, knowledge graphs, and layered agent "
        "memory. Although serverless NoSQL databases eliminate cluster sizing, developers lack controlled evidence "
        "comparing competing serverless architectures on realistic AI corpora. This study synthesizes 24 peer-reviewed "
        "publications (2021–2026) and 2026 platform releases alongside an eight-dimension benchmark comparing Firebase "
        "Firestore (document store) and Amazon DynamoDB (key-value/document hybrid) under identical Docker quotas "
        "(2.0 vCPUs, 3.5 GiB RAM, 2.5 GiB JVM heap) in isolated in-memory parity over 100,000 real arXiv CS/AI papers "
        "enriched with 384-dimensional all-MiniLM-L6-v2 embeddings. Across five counterbalanced blocks with fresh "
        "containers and warm-up (Benchmark v2), Firestore's bulk-insert advantage (20.32 vs. 25.29 s; ratio 1.247, "
        "95% CI [1.160, 1.341]) decomposes cleanly into batch-size effects (+9.9%), GSI ALL write overhead (+7.6%), "
        "and residual engine speed (+5.5%). DynamoDB Local is 9.9% faster on point lookups (1.38 vs. 1.52 ms; 95% CI "
        "[0.839, 0.969]), while partial updates show no conclusive difference (95% CI [0.865, 1.560]). On composite "
        "filtering (verified SHA-256 identical IDs), DynamoDB Local is 77.9x faster (15.01 vs. 1,168.95 ms) due to "
        "SQLite B-tree GSI indexing versus Firestore Emulator linear scans. Per-category COUNT wins 8 of 13 categories "
        "for DynamoDB (crossover 5,432–9,381 docs) against flat ~1.1 s Firestore scans. Official storage formulas "
        "reveal default Firestore auto-indexing totals 1,034.0 MiB (755.0 MiB indexes; 496.6 MiB with 3 large fields "
        "exempt) versus 562.8 MiB (DynamoDB GSI ALL) and 297.3 MiB (GSI KEYS_ONLY). Incorporating 2026 native "
        "SearchVectors and Firestore Enterprise Pipelines, we map five AI workloads and propose a polyglot AI Research "
        "Copilot architecture."
    )
    abs_cell = info_tbl.rows[1].cells[1]
    clear_paragraph(abs_cell.paragraphs[0])
    abs_cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    abs_cell.paragraphs[0].paragraph_format.line_spacing = 1.0
    add_run_styled(abs_cell.paragraphs[0], abs_text, size_pt=9.2)

    kw_cell = info_tbl.rows[3].cells[0]
    clear_paragraph(kw_cell.paragraphs[0])
    add_run_styled(
        kw_cell.paragraphs[0],
        "Serverless NoSQL, Firebase Firestore, Amazon DynamoDB, AI Workloads, Empirical Benchmark",
        size_pt=9.0,
        italic=True,
    )

    # =========================================================================
    # 1. INTRODUCTION
    # =========================================================================
    add_section_heading(doc, "1. Introduction")
    add_body_p(
        doc,
        "Data pipelines for production artificial intelligence (AI) extend far beyond normalized relational tables. "
        "Contemporary MLOps and large language model (LLM) systems store evolving semi-structured metadata, serve "
        "real-time online inference features, execute dense vector similarity retrieval for Retrieval-Augmented "
        "Generation (RAG), traverse citation or entity relations for GraphRAG, and persist multi-tiered agent memory "
        "(Kreuzberger et al., 2023; Pan, Wang, & Li, 2024; Peng et al., 2026; Zhang et al., 2025). While relational "
        "engines excel at strict schema enforcement and multi-table joins, they often struggle to absorb bursty AI "
        "traffic and scale horizontally without administrative overhead (Khan et al., 2023; Dong et al., 2024).",
        size_pt=body_pt,
    )
    add_body_p(
        doc,
        "Serverless cloud-native NoSQL databases address these operational pressures by decoupling stateless request "
        "routing from elastic distributed storage (Hassan et al., 2021; Li et al., 2022; Mullapudi, 2025). Two leading "
        "commercial services anchor distinct engineering philosophies: Google's Firebase Firestore, a hierarchical "
        "document store emphasizing strong global consistency and live client synchronization (Bell et al., 2026), and "
        "Amazon DynamoDB, a key-value/document hybrid engineered for low single-digit millisecond latency at extreme "
        "throughput (Elhemali et al., 2022). Both platforms evolved markedly in 2026—Firestore Enterprise achieved "
        "general availability (GA) for Pipeline queries with correlated-subquery JOINs (Chen & Nguyen, 2026), while "
        "DynamoDB launched native ANN vector search via SearchVectors in August 2026 (Amazon Web Services, 2026).",
        size_pt=body_pt,
    )
    add_body_p(
        doc,
        "This paper provides a balanced eight-dimension evaluation linking architectural literature with controlled "
        "empirical benchmarking over 100,000 real arXiv CS/AI papers enriched with 384-dimensional embeddings. Our "
        "contributions are: (1) a four-cluster synthesis of 24 peer-reviewed studies (2021–2026) and 2026 platform "
        "releases; (2) a reproducible Docker Compose benchmark controlling CPU, RAM, JVM heap, and in-memory parity "
        "across five operations; (3) a critical separation of intrinsic API/model behavior from local emulator "
        "artifacts—including per-category COUNT crossover analysis and methodological hardening; and (4) an updated "
        "five-stage AI pipeline mapping culminating in a polyglot Real-Time Collaborative AI Research Copilot design.",
        size_pt=body_pt,
    )

    # =========================================================================
    # 2. RELATED WORK
    # =========================================================================
    add_section_heading(doc, "2. Related Work")

    add_subsection_heading(doc, "2.1 Cloud-Native and Serverless Database Architectures")
    add_body_p(
        doc,
        "Recent database surveys highlight compute-storage disaggregation and elastic multi-tenant scheduling as "
        "defining principles of cloud-native systems (Dong et al., 2024; Barnhart et al., 2024; Mullapudi, 2025), "
        "building upon broader serverless execution taxonomies (Hassan et al., 2021; Li et al., 2022). Engineering "
        "disclosures from Google and AWS illustrate contrasting serverless trade-offs: Bell et al. (2026) describe how "
        "Cloud Firestore combines a distributed real-time query matcher with Autopilot and Slicer to maintain globally "
        "consistent live queries, whereas Elhemali et al. (2022) detail DynamoDB's stateless request routers, B-tree "
        "SSD storage nodes, consistent hashing, and heat-driven partition splitting (split-for-heat).",
        size_pt=body_pt,
    )

    add_subsection_heading(doc, "2.2 Consistency Trade-Offs, Distributed Transactions, and Benchmarking")
    add_body_p(
        doc,
        "Systematic reviews show that modern cloud NoSQL engines transcend the early eventual-consistency-only "
        "stereotype (Khan et al., 2023; Ahmed et al., 2023), with DynamoDB supporting lock-free two-phase commit "
        "transactions via timestamp ordering across partitions (Idziorek et al., 2023). Nevertheless, consistency "
        "carries measurable cost: evaluating Cassandra, MongoDB, and Redis with YCSB, Ferreira et al. (2025) "
        "demonstrated that raising consistency from eventual to strong substantially degrades throughput and latency "
        "in cloud-distributed NoSQL systems. Applied studies further underscore schema and network impacts: Semma et "
        "al. (2023) evaluated client-side versus Cloud Function pre-aggregated summary documents to lower Firestore "
        "read costs and response sizes; Kot and Smołka (2023) measured single-record mobile Cloud Firestore latencies "
        "of 92–122 ms (read), 77–128 ms (update), and 95–181 ms (create), attributing overhead primarily to network "
        "conditions and server distance; and Kim et al. (2023) stressed reproducible multi-run percentile methodology.",
        size_pt=body_pt,
    )

    add_subsection_heading(doc, "2.3 Data Management for RAG, Vector Search, Feature Stores, and Agent Memory")
    add_body_p(
        doc,
        "RAG architectures ground LLMs in external knowledge corpora via dense retrieval and hybrid metadata filtering "
        "(Huang & Huang, 2026; Wu et al., 2026; Nandi et al., 2026). Pan, Wang, and Li (2024) contrast native Vector "
        "DBMSs (offering explicit HNSW and quantization tuning) against vector extensions inside operational stores, "
        "while GraphRAG surveys confirm that multi-hop entity reasoning still favors native graph adjacency (Pan et "
        "al., 2024; Peng et al., 2026). Within MLOps pipelines (Kreuzberger et al., 2023), online feature stores "
        "demand strict millisecond latency and controlled freshness scheduling (Liu et al., 2023; Wooders et al., "
        "2023), and LLM agents separate ephemeral session memory, episodic logs, and user-facing dialogue history "
        "(Zhang et al., 2025). Yet no peer-reviewed study jointly benchmarks Firestore and DynamoDB under identical "
        "local quotas on a 100,000-paper AI embedding corpus while reflecting their 2026 query and vector releases.",
        size_pt=body_pt,
    )

    # =========================================================================
    # 3. METHODS
    # =========================================================================
    add_section_heading(doc, "3. Methods")

    add_subsection_heading(doc, "3.1 Controlled Docker Environment and Experimental Evolution")
    add_body_p(
        doc,
        "Because both systems are proprietary cloud services, local benchmarking uses official vendor runtimes "
        "(amazon/dynamodb-local:2.5.3 and firebase-tools@13.29.1 on Temurin 21 JRE) orchestrated via Docker Compose "
        "on one host (Table 1). To prevent an unfair disk-fsync asymmetry observed during preliminary 1,000-record "
        "dry-runs, DynamoDB Local ran in -inMemory -sharedDb mode to match Firestore Emulator's intrinsic in-memory "
        "execution under identical resource caps (2.0 vCPUs, 3.5 GiB RAM, JVM heap -Xms512m -Xmx2560m), executed "
        "sequentially in isolation. Beyond the initial three-run baseline (v1), we engineered a hardened five-block "
        "protocol (v2: scripts/run_v2.ps1 and benchmark_v2.py) that recreates fresh containers before every variant, "
        "runs JVM warm-up, counterbalances execution order on even blocks, isolates batch size (25 vs. 400) and GSI "
        "projection (ALL vs. KEYS_ONLY vs. no GSI), checks SHA-256 document-ID equality on filters, computes "
        "formula-based data+index storage for both engines, and captures cgroup v2 memory.peak.",
        size_pt=body_pt,
    )

    add_jicsa_table(
        doc,
        "Table 1  Verified Host Hardware, Software, and Identical Container Quotas",
        ["Component", "Verified Specification"],
        [
            ["Host CPU & RAM", f"{env['cpu_name'].strip()} ({env['cpu_cores']}C/{env['cpu_threads']}T, {env['cpu_max_clock_mhz']} MHz); {env['ram_total_gb']} GB RAM"],
            ["OS, Kernel & Docker", f"{env['os_caption']} (Build {env['os_version']}); WSL2 {env['wsl_kernel']}; {env['docker_version']}"],
            ["DynamoDB Local", "amazon/dynamodb-local:2.5.3 (-sharedDb -inMemory); 2.0 vCPUs, 3.5 GiB RAM, JVM -Xms512m -Xmx2560m"],
            ["Firestore Emulator", "eclipse-temurin:21-jre + firebase-tools@13.29.1; 2.0 vCPUs, 3.5 GiB RAM, JVM -Xms512m -Xmx2560m"],
            ["Client Runner", "python:3.11.18-slim (boto3 1.35.99, google-cloud-firestore 2.19.0, fastembed 0.5.1, scipy 1.14.1)"],
        ],
        col_widths_cm=[3.8, 12.0],
        font_size_pt=8.4,
    )

    add_subsection_heading(doc, "3.2 100,000-Record arXiv Embedding Corpus, Schema, and Workload")
    add_body_p(
        doc,
        f"We streamed {ds['num_records']:,} real CS/AI publications ({ds['year_range'][0]}–{ds['year_range'][1]}, "
        f"13 categories; top: cs.LG 23.52%, cs.CV 20.62%, cs.AI 13.67%, cs.CL 13.02%) from HuggingFace "
        f"({ds['source_dataset']}, seed={ds['seed']}) and generated 384-dimensional float32 embeddings (1,536 bytes) "
        f"via {ds['embedding_model']} (Parquet {ds['parquet_size_mb']} MB, SHA-256 verified). Both stores used paper_id "
        f"as primary key, 1,536-byte binary buffers for embeddings, and composite category+year indexing (Firestore "
        f"firestore.indexes.json vs. DynamoDB GSI_CategoryYear with PK=primary_category, SK='YYYY#paper_id'). Five "
        f"workloads were timed via perf_counter() with identical deterministic keys (seed=42): bulk_insert (100,000 "
        f"records, 8 workers; script batch 400 [~1.1 MiB] in Firestore vs. 25 in DynamoDB), read_by_key (5,000 strong "
        f"lookups), filter_query (200 queries, limit 100), aggregation_count (50 category counts), and partial_update "
        f"(5,000 updates). Note that returning 20,000 filter rows in v1 confirms limit compliance (200 × 100), whereas "
        f"v2 explicitly verifies returned document-ID SHA-256 equivalence across engines.",
        size_pt=body_pt,
    )

    # =========================================================================
    # 4. RESULTS
    # =========================================================================
    add_section_heading(doc, "4. Results")

    add_subsection_heading(doc, "4.1 Architectural Comparison Across Dimensions 1–7")
    add_jicsa_table(
        doc,
        "Table 2  Architectural Comparison of Firebase Firestore and Amazon DynamoDB (Dimensions 1–7, Updated Dec 2026)",
        ["Dim.", "Criterion", "Firebase Firestore", "Amazon DynamoDB"],
        [
            ["1", "Origin & Goal", "Google Cloud (GA 2019); live reactive queries, strong global sync, & offline-first web/mobile (Bell et al., 2026).", "AWS (2012); low single-digit ms average latency (1 KB item, server-side) up to 89.2M req/s (Elhemali et al., 2022)."],
            ["2", "Data Model", "Hierarchical Document Store (Collections → Docs → Subcollections); VectorValue (≤2,048 dim); max 1 MiB/doc.", "Key-Value & Document Hybrid (Tables → Items); mandatory PK (+ optional SK); compact Binary (B); max 400 KB/item."],
            ["3", "Storage & Sharding", "Spanner/Colossus + live query matchers (Autopilot/Slicer); lexicographical range tablets (monotonic ID hotspotting); Paxos + TrueTime.", "Stateless Request Routers + B-tree SSD + WAL; consistent-hash PK + Adaptive Capacity / split-for-heat; 3-AZ Paxos."],
            ["4", "Query API & Indexes", "gRPC/WebChannel SDK; onSnapshot; auto single-field + composite indexes; server-side count/sum/avg & cloud KNN; Enterprise Pipelines GA Apr 2026 adds JOIN subqueries & preview full-text (Chen & Nguyen, 2026).", "REST/HTTPS SDK & PartiQL; GetItem/Query/Scan; ≤5 LSIs & ≤20 GSIs; native ANN Vector Search GA Aug 2026 via SearchVectors + inline filters (AWS, 2026); no JOIN or analytical aggregations."],
            ["5", "Consistency & ACID", "CP (PC/EC); default Strong Consistency globally; ACID multi-doc (old 500-write cap removed in 2023; 10 MiB request limit remains); offline eventual sync.", "Tunable Read: PC/EL eventual (0.5 RCU) or PC/EC strong (1 RCU); lock-free 2PC ACID ≤100 items / 4 MB (Idziorek et al., 2023)."],
            ["6", "Scalability & HA", "Serverless horizontal; 500/50/5 ramp-up guideline; ~1 write/s sustained per doc; 99.99%–99.999% SLA; PITR & TTL.", "Serverless (instant On-Demand / Provisioned); optional DAX cache; 99.99%–99.999% SLA; 35-day PITR, Streams, free TTL."],
            ["7", "Ecosystem & Cost", "GCP, Vertex AI, Genkit, LangChain; billed per doc read/write/delete + data/index storage (Semma et al., 2023).", "AWS, boto3, SageMaker, Bedrock, Lambda Streams, LangChain; billed per RCU (4 KB) / WCU (1 KB) + table/GSI storage."],
        ],
        col_widths_cm=[0.8, 2.5, 6.25, 6.25],
        font_size_pt=7.9,
    )

    add_subsection_heading(doc, "4.2 Empirical Performance on 100,000 arXiv Records (Dimension 8)")
    if has_v2:
        variant_en = {
            "ddb_all": "DynamoDB (GSI ALL)",
            "ddb_keys": "DynamoDB (KEYS_ONLY)",
            "ddb_nogsi": "DynamoDB (No GSI)",
            "fs_400": "Firestore (Batch 400)",
            "fs_25": "Firestore (Batch 25)",
        }
        v2_res_rows = [
            [
                r["operasi"],
                variant_en.get(r["varian"], r["varian"]),
                f"{float(r['wall_s']):.2f} ± {float(r['wall_s_sd']):.2f}",
                f"{float(r['ops_s']):,.2f} ± {float(r['ops_s_sd']):,.2f}",
                f"{float(r['mean_ms']):.2f} ± {float(r['mean_ms_sd']):.2f}",
                f"{float(r['p95_ms']):.2f}",
                f"{float(r['p99_ms']):.2f}",
            ]
            for r in v2_ops
        ]
        add_jicsa_table(
            doc,
            "Table 3  Five-Block Counterbalanced Benchmark v2 Performance Over 100,000 arXiv Records (Mean ± SD)",
            ["Operation", "Variant", "Wall (s)", "Throughput (ops/s)", "Mean (ms)", "p95 (ms)", "p99 (ms)"],
            v2_res_rows,
            col_widths_cm=[2.6, 3.1, 2.2, 2.8, 2.3, 1.4, 1.4],
            font_size_pt=7.8,
            right_align_cols={2, 3, 4, 5, 6},
        )

        comp_en = {
            "Bulk insert: konfigurasi awal": "Bulk insert: baseline config",
            "Bulk insert: batch sama (25), DynamoDB dengan GSI ALL": "Bulk insert: equal batch (25), DDB GSI ALL",
            "Bulk insert: batch sama (25), DynamoDB tanpa GSI": "Bulk insert: equal batch (25), DDB no GSI",
            "Bulk insert: biaya GSI ALL": "Bulk insert: GSI ALL overhead",
            "Bulk insert: efek batch 25 vs 400 di Firestore": "Bulk insert: Firestore batch 25 vs 400",
            "Read by key": "Read by key (5,000 ops)",
            "Partial update": "Partial update (5,000 ops)",
            "Filter query": "Filter query (50 ops, limit 100)",
            "COUNT: GSI ALL vs KEYS_ONLY": "COUNT: DDB GSI ALL vs KEYS_ONLY",
        }
        ratio_lbl_en = {
            "DynamoDB (GSI ALL) / Firestore (batch 400)": "DDB (ALL) / FS (400)",
            "DynamoDB (GSI ALL) / Firestore (batch 25)": "DDB (ALL) / FS (25)",
            "DynamoDB (tanpa GSI) / Firestore (batch 25)": "DDB (NoGSI) / FS (25)",
            "DynamoDB (GSI ALL) / DynamoDB (tanpa GSI)": "DDB (ALL) / DDB (NoGSI)",
            "Firestore (batch 25) / Firestore (batch 400)": "FS (25) / FS (400)",
            "DynamoDB (GSI ALL) / DynamoDB (GSI KEYS_ONLY)": "DDB (ALL) / DDB (KEYS)",
        }
        verdict_en = {
            "Firestore (batch 400) lebih cepat": "Firestore (batch 400) faster",
            "Firestore (batch 25) lebih cepat": "Firestore (batch 25) faster",
            "DynamoDB (tanpa GSI) lebih cepat": "DynamoDB (no GSI) faster",
            "DynamoDB (GSI ALL) lebih cepat": "DynamoDB (GSI ALL) faster",
            "tidak meyakinkan (CI memuat 1)": "Inconclusive (95% CI includes 1)",
        }
        add_jicsa_table(
            doc,
            "Table 4  Paired Five-Block Benchmark v2 Time Ratios with 95% Student-t Confidence Intervals",
            ["Comparison", "Time Ratio", "Ratio", "95% CI", "Conclusion"],
            [
                [
                    comp_en.get(r["perbandingan"], r["perbandingan"]),
                    ratio_lbl_en.get(r["rasio_waktu"], r["rasio_waktu"]),
                    r["rasio"],
                    f"[{r['ci95_bawah']}, {r['ci95_atas']}]",
                    verdict_en.get(r["simpulan"], r["simpulan"]),
                ]
                for r in v2_ratios
            ],
            col_widths_cm=[4.8, 3.1, 1.2, 2.4, 4.3],
            font_size_pt=7.7,
            right_align_cols={2},
        )

        add_jicsa_figure(doc, v2_sum_dir / "fig_v2_bulk_insert_en.png", "Fig. 1  Bulk insert wall-clock time (100,000 records, 5-block mean ± SD) decomposing batch size (25 vs. 400) and GSI overhead.", width_inches=4.95)
        add_jicsa_figure(doc, v2_sum_dir / "fig_v2_count_per_kategori_en.png", "Fig. 2  Per-category COUNT latency (log scale, 5-block mean) across all 13 arXiv categories comparing DynamoDB GSI ALL, KEYS_ONLY, and Firestore count().", width_inches=5.0)

        add_body_p(
            doc,
            "Across all five counterbalanced blocks, correctness checks passed 100% (5,000/5,000 point lookups found, "
            "all category counts exact, and SHA-256 hashes of returned filter_query document IDs identical across engines). "
            "Table 4 and Fig. 1 cleanly decompose the baseline bulk-insert gap (20.32 ± 2.27 s for Firestore batch 400 vs. "
            "25.29 ± 2.32 s for DynamoDB GSI ALL; ratio 1.247, 95% CI [1.160, 1.341]—narrower than v1's un-warmed 1.44×): "
            "reducing Firestore from batch 400 to batch 25 adds +9.9% (ratio 1.099), DynamoDB's GSI ALL adds +7.6% over "
            "no-GSI (ratio 1.076), and a +5.5% engine margin remains at equal batch 25 without GSI (1.099 × 1.076 × 1.055 = "
            "1.247). Eliminating v1's JVM warm-up and order bias reverses read_by_key: DynamoDB Local (1.38 ± 0.20 ms) is "
            "9.9% faster than Firestore Emulator (1.52 ± 0.19 ms; ratio 0.901, 95% CI [0.839, 0.969]), whereas partial_update "
            "shows no conclusive difference (1.78 vs. 1.55 ms; ratio 1.162, 95% CI [0.865, 1.560]). On filter_query, "
            "DynamoDB Local averages 15.01 ms versus 1,168.95 ms (77.9× faster, ratio 0.013). On COUNT across all 13 "
            "categories (Fig. 2), DynamoDB wins 8 of 13 categories (21.7 ms on cs.NE [658 docs] to 690.5 ms on cs.CR "
            "[5,432 docs]), crossing over between 5,432 and 9,381 documents (cs.RO: 2,003.8 vs. 1,135.5 ms; cs.LG [23,518 "
            "docs]: 12,200.9 vs. 1,143.9 ms) while Firestore Emulator stays flat (1,093–1,185 ms). Notably, DynamoDB GSI "
            "KEYS_ONLY showed no conclusive COUNT speedup locally (ratio 0.941, 95% CI [0.855, 1.036]): inspecting "
            "DescribeTable and pagination counts confirmed DynamoDB Local 2.5.3 still retains full item payloads in SQLite "
            "KEYS_ONLY indexes (IndexSizeBytes = 285.1 MB, identical to table size; 64 one-MB pages on cs.LG).",
            size_pt=body_pt,
        )

        st_en = {
            "Firestore, indeks otomatis bawaan": "Firestore (Default Auto-Index)",
            "Firestore, 3 field besar dikecualikan": "Firestore (3 Large Fields Exempt)",
            "DynamoDB, GSI ALL": "DynamoDB (GSI ALL)",
            "DynamoDB, GSI KEYS_ONLY": "DynamoDB (GSI KEYS_ONLY)",
        }
        add_jicsa_table(
            doc,
            "Table 5  Official Formula-Calculated Storage (Data + Indexes, 100k Records) and cgroup v2 Peak Memory",
            ["Storage Configuration", "Data (MiB)", "Index (MiB)", "Total (MiB)"],
            [[st_en.get(r["konfigurasi"], r["konfigurasi"]), r["data_MiB"], r["indeks_MiB"], r["total_MiB"]] for r in v2_storage],
            col_widths_cm=[7.4, 2.8, 2.8, 2.8],
            font_size_pt=8.0,
            right_align_cols={1, 2, 3},
        )
        add_jicsa_figure(doc, v2_sum_dir / "fig_v2_penyimpanan_en.png", "Fig. 3  Official formula-calculated storage footprint (data + indexes) for default and index-optimized schemas.", width_inches=4.85)
        mem_map = {r["varian"]: f"{float(r['peak_GiB']):.3f} ± {float(r['sd']):.3f} GiB" for r in v2_mem}
        add_body_p(
            doc,
            f"Table 5 and Fig. 3 highlight a decisive storage reversal once automatic indexing is accounted for: under "
            f"Google Cloud's official formula, Firestore's default single-field auto-indexing adds 755.0 MiB of index "
            f"entries (2.71× the 279.0 MiB document payload) for 1,034.0 MiB total; exempting embedding_f32, abstract, and "
            f"title cuts total storage by 52.0% to 496.6 MiB. DynamoDB GSI ALL totals 562.8 MiB (281.4 + 281.4 MiB), "
            f"whereas cloud GSI KEYS_ONLY is leanest at 297.3 MiB (only 15.9 MiB index—94.3% smaller than GSI ALL and "
            f"71.2% below default Firestore). Measured via Linux cgroup v2 memory.peak across five fresh-container blocks, "
            f"peak container RAM reached {mem_map.get('ddb_all', '')} (ddb_all), {mem_map.get('ddb_keys', '')} (ddb_keys), "
            f"and {mem_map.get('fs_400', '')} (fs_400) for full five-operation runs, while bulk-only variants peaked at "
            f"{mem_map.get('ddb_nogsi', '')} (ddb_nogsi) and {mem_map.get('fs_25', '')} (fs_25)—reflecting both index "
            f"layout and JVM heap behavior.",
            size_pt=body_pt,
        )
    else:
        add_body_p(doc, "Benchmark v2 summary files not found.", size_pt=body_pt)

    # =========================================================================
    # 5. DISCUSSION
    # =========================================================================
    add_section_heading(doc, "5. Discussion")

    add_subsection_heading(doc, "5.1 Reconciling Local Emulator Findings with Cloud Production Literature")
    add_body_p(
        doc,
        "Separating intrinsic API semantics from single-node emulator artifacts is essential when interpreting local "
        "NoSQL benchmarks (Kim et al., 2023). First, our factorial v2 decomposition quantifies how batch size (+9.9%) "
        "and GSI write amplification (+7.6%) explain most of Firestore Emulator's bulk-load lead over DynamoDB Local, "
        "whereas in cloud production DynamoDB On-Demand scales parallel writes instantly (Elhemali et al., 2022) "
        "while Firestore enforces 500/50/5 ramp-up pacing (Bell et al., 2026). Second, once JVM warm-up and order "
        "effects are controlled, DynamoDB Local outperforms Firestore Emulator by 9.9% on read_by_key while "
        "partial_update is inconclusive (CI includes 1), refuting naive assumptions that gRPC automatically dominates "
        "JSON/HTTP locally. In production cloud deployments, Elhemali et al. (2022) report low single-digit millisecond "
        "averages server-side for 1 KB DynamoDB items, whereas Kot and Smołka (2023) record 92–122 ms reads, 77–128 ms "
        "updates, and 95–181 ms creates on mobile Cloud Firestore driven by network latency and server distance; more "
        "broadly, Ferreira et al. (2025) confirm on Cassandra, MongoDB, and Redis that stronger consistency carries "
        "throughput penalties. Third, DynamoDB Local's 77.9× lead on filter_query reflects SQLite B-tree materialization "
        "versus Firestore Emulator linear scanning, whereas Cloud Firestore materializes Spanner composite indexes so "
        "latency scales with result size (Bell et al., 2026). Fourth, per-category COUNT shows DynamoDB wins small-to-"
        "medium partitions (≤5,432 docs) while 1 MB pagination penalizes large partitions; although DynamoDB Local 2.5.3 "
        "does not prune KEYS_ONLY SQLite storage, AWS cloud KEYS_ONLY GSIs cut index size by 94.3% (15.9 vs. 281.4 MiB) "
        "and complement Streams counters, while Cloud Firestore's official server-side count() and Cloud Function "
        "summary patterns (Semma et al., 2023) avoid full-document reads.",
        size_pt=body_pt,
    )

    add_subsection_heading(doc, "5.2 Mapping to Five AI Pipeline Stages and Polyglot Case Study")
    add_body_p(
        doc,
        "Table 6 maps both platforms across five AI pipeline requirements reflecting 2026 capabilities. Notably, "
        "Amazon DynamoDB's GA release of native ANN vector search via SearchVectors with inline metadata filters in "
        "August 2026 (Amazon Web Services, 2026) places both DynamoDB and Cloud Firestore (VectorValue + findNearest) "
        "on strong footing for integrated serverless RAG within their respective clouds. Dedicated Vector DBMSs such "
        "as Qdrant or Milvus remain warranted when teams require multi-cloud/on-premise portability, explicit HNSW "
        "hyperparameter and quantization tuning, or hybrid BM25+dense retrieval (Pan, Wang, & Li, 2024; Huang & "
        "Huang, 2026). For real-time online feature stores, DynamoDB remains decisively stronger (Elhemali et al., "
        "2022; Liu et al., 2023; Wooders et al., 2023). Neither store replaces native Graph DBs (Neo4j/Neptune) for "
        "multi-hop GraphRAG (Peng et al., 2026; Pan et al., 2024), while agent memory benefits from combining "
        "Firestore's live collaborative UI sync (onSnapshot) with DynamoDB's TTL-governed session checkpoints and "
        "Streams telemetry (Zhang et al., 2025). Figure 4 illustrates this complementary architecture for a Real-Time "
        "Collaborative AI Research Copilot built over our 100,000-paper arXiv corpus.",
        size_pt=body_pt,
    )

    add_jicsa_table(
        doc,
        "Table 6  Updated AI Pipeline Suitability Mapping (Reflecting 2026 Vector Search & Pipelines Releases)",
        ["AI Pipeline Stage", "Firebase Firestore", "Amazon DynamoDB", "Recommended Pattern"],
        [
            ["Training Data & Metadata", "High (4/5)", "Moderate–High (3.5/5)", "Firestore for flexible catalogs (exempt large fields from auto-index); DynamoDB + S3 for high-velocity ingestion"],
            ["Vector Search & RAG", "High (4/5 — findNearest)", "High (4/5 — SearchVectors GA Aug 2026)", "Either engine for unified cloud-native RAG; Qdrant/Milvus for multi-cloud portability, HNSW tuning, or hybrid BM25"],
            ["Feature Store & Inference", "Limited (2/5)", "Very High (5/5)", "Amazon DynamoDB (plus DAX if sub-millisecond serving is required)"],
            ["Knowledge Graph / GraphRAG", "Low–Mod (1.5/5)", "1-Hop Only (2/5)", "Native Graph DB (Neo4j/Neptune) for multi-hop GraphRAG"],
            ["Logging & Agent Memory", "High — Live UI (4/5)", "Very High — State/TTL (5/5)", "Hybrid: Firestore (live collaborative UI) + DynamoDB (checkpoints, free TTL, Streams logs)"],
        ],
        col_widths_cm=[3.3, 2.7, 3.1, 6.7],
        font_size_pt=8.0,
    )

    add_jicsa_figure(doc, charts_dir / "fig5_hybrid_ai_architecture.png", "Fig. 4  Polyglot persistence reference architecture for the Real-Time Collaborative AI Research Copilot case study.", width_inches=4.95)

    add_subsection_heading(doc, "5.3 Threats to Validity and Limitations")
    add_body_p(
        doc,
        "Seven methodological bounds govern this study: (1) local emulators omit multi-region Paxos replication, "
        "cross-AZ network RTT, and cloud partition splits; (2) asymmetric local indexing—Firestore Emulator's linear "
        "collection scan versus DynamoDB Local's SQLite B-tree GSI—means the 76× filter gap must not be extrapolated "
        "to cloud production; (3) baseline v1 reused containers across runs, exhibiting JVM warm-up drift on Firestore "
        "(bulk insert 4,529 → 4,732 → 4,886 ops/s; reads 549 → 614 → 725 ops/s), addressed in v2 via fresh container "
        "restarts and warm-up; (4) v1 used a fixed execution order (DynamoDB first), resolved via counterbalanced "
        "blocks in v2; (5) sequential single-client execution measures single-thread latency rather than peak server "
        "concurrency; (6) storage comparisons rely on official formula calculations rather than cloud billing; and "
        "(7) despite storing 100,000 384-dim embeddings, native vector similarity search (SearchVectors and "
        "findNearest) could not be benchmarked locally on emulators.",
        size_pt=body_pt,
    )

    # =========================================================================
    # 6. CONCLUSION
    # =========================================================================
    add_section_heading(doc, "6. Conclusion")
    add_body_p(
        doc,
        "Combining a synthesis of 24 peer-reviewed studies (2021–2026), 2026 platform releases, and five-block "
        "counterbalanced 100,000-record arXiv benchmarks (Benchmark v2), this work shows that Firebase Firestore and "
        "Amazon DynamoDB serve complementary layers in modern AI architectures. Factorial isolation demonstrates how "
        "batching (+9.9%) and GSI write amplification (+7.6%) dominate bulk-insert differences (20.32 vs. 25.29 s; "
        "ratio 1.247), while DynamoDB Local is 9.9% faster on read_by_key (1.38 vs. 1.52 ms; 95% CI [0.839, 0.969]), "
        "partial_update is inconclusive (CI includes 1), filter_query favors DynamoDB Local by 77.9× with verified "
        "SHA-256 identical IDs due to B-tree indexing versus emulator linear scans, and per-category COUNT favors "
        "DynamoDB on 8 of 13 categories (≤5,432 docs) while revealing that DynamoDB Local 2.5.3 does not physically "
        "prune KEYS_ONLY storage. Official storage formulas further show that exempting large fields reduces Firestore "
        "storage by 52.0% (1,034.0 → 496.6 MiB) while cloud DynamoDB KEYS_ONLY achieves 297.3 MiB. With both platforms "
        "now supporting native cloud vector search (Firestore findNearest and DynamoDB SearchVectors GA August 2026), "
        "Firestore excels in real-time collaborative and offline-first AI clients, whereas DynamoDB leads in online "
        "feature stores, TTL-managed agent checkpoints, and high-throughput MLOps telemetry.",
        size_pt=body_pt,
    )

    # =========================================================================
    # ACKNOWLEDGMENTS, CONFLICT OF INTEREST, AUTHOR CONTRIBUTION, REFERENCES
    # =========================================================================
    add_section_heading(doc, "Acknowledgments")
    add_body_p(
        doc,
        "The authors thank the Faculty of Informatics and Electrical Engineering (FITE), Institut Teknologi Del, and "
        "the 12S3102 Advanced Database instructors. All scripts, Docker setups, raw results, and charts are archived "
        "at https://github.com/ImmanuelTambunan/nosql-ai-kel22-benchmark-firestore-dynamodb.",
        size_pt=body_pt,
    )
    add_body_p(
        doc,
        "During this work, the authors used two generative AI tools: Antigravity (Gemini models) to clarify "
        "distributed database concepts, assist in writing/debugging v1 benchmark and document-builder scripts, and "
        "assist with initial manuscript drafting and academic English editing; and Claude to audit factual and "
        "bibliographic accuracy, prepare the correction checklist, and design the hardened Benchmark v2 scripts. "
        "All citations and 2026 release notes were verified against primary DOIs/URLs in Mendeley, all benchmark "
        "metrics originate from genuine local runs without data fabrication, and both authors reviewed, edited in "
        "their own words, and take full responsibility for the manuscript.",
        bold_prefix="Generative AI Disclosure: ",
        size_pt=body_pt,
    )

    add_section_heading(doc, "Conflict of Interest")
    add_body_p(doc, "The authors declare that there is no conflict of interest regarding the publication of this paper.", size_pt=body_pt)

    add_section_heading(doc, "Author Contribution")
    add_body_p(
        doc,
        "The authors confirm contribution to the paper as follows: study conception and design: Immanuel Alexander "
        "Tambunan, Choqy Pananda Sirait; Amazon DynamoDB profiling, Docker orchestration, dataset generation, and "
        "benchmark execution: Immanuel Alexander Tambunan; Firebase Firestore profiling, 2026 documentation checks, "
        "Mendeley reference curation, and Firestore result review: Choqy Pananda Sirait; analysis, AI case study, "
        "and manuscript preparation: Immanuel Alexander Tambunan, Choqy Pananda Sirait. Both authors reviewed the "
        "results and approved the final version of the manuscript.",
        size_pt=body_pt,
    )

    add_section_heading(doc, "References")
    refs = [
        ("Ahmed, J., Karpenko, A., Tarasyuk, O., Gorbenko, A., & Sheikh-Akbari, A. (2023). Consistency issue and related trade-offs in distributed replicated systems and databases: A review. ", "Radioelectronic and Computer Systems", ", (2), 171–179. https://doi.org/10.32620/reks.2023.2.14"),
        ("Amazon Web Services. (2026, August 5). ", "Amazon DynamoDB now supports native vector search", ". AWS What's New. https://aws.amazon.com/about-aws/whats-new/2026/08/amazon-dynamodb-vector-search/"),
        ("Barnhart, B., Brooker, M., Chinenkov, D., Hooper, T., Im, J., Jha, P. C., Kraska, T., Kurakula, A., Kuznetsov, A., McAlister, G., Muthukrishnan, A., Narayanan, A., Terry, D., Urgaonkar, B., & Yan, J. (2024). Resource management in Aurora Serverless. ", "Proceedings of the VLDB Endowment, 17", "(12), 4038–4050. https://doi.org/10.14778/3685800.3685825"),
        ("Bell, M., Gay, D., Jacobsson, P., Kesavan, R., Lal, N., Li, X., & Wu, H. (2026). The Live Database: Firestore's scalable and consistent realtime queries. ", "Proceedings of the VLDB Endowment, 19", "(12), 4130–4142. https://doi.org/10.14778/3827998.3828021"),
        ("Chen, M., & Nguyen, M. (2026, April). ", "Firestore levels up: Bringing the power of search and JOINs to NoSQL", ". Firebase Blog. https://firebase.blog/posts/2026/04/firestore-pipelines-ga/"),
        ("Dong, H., Zhang, C., Li, G., & Zhang, H. (2024). Cloud-native databases: A survey. ", "IEEE Transactions on Knowledge and Data Engineering, 36", "(12), 7772–7791. https://doi.org/10.1109/TKDE.2024.3397508"),
        ("Elhemali, M., Gallagher, N., Gordon, N., Idziorek, J., Krog, R., Lazier, C., Mo, E., Mritunjai, A., Perianayagam, S., Rath, T., Sivasubramanian, S., Sorenson, J. C., III, Sosothikul, S., Terry, D., & Vig, A. (2022). Amazon DynamoDB: A scalable, predictably performant, and fully managed NoSQL database service. In ", "2022 USENIX Annual Technical Conference (USENIX ATC 22)", " (pp. 1037–1048). USENIX Association. https://www.usenix.org/conference/atc22/presentation/elhemali"),
        ("Ferreira, S., Mendonça, J., Nogueira, B., Tiengo, W., & Andrade, E. (2025). Benchmarking consistency levels of cloud-distributed NoSQL databases using YCSB. ", "IEEE Access, 13", ", 63428–63438. https://doi.org/10.1109/ACCESS.2025.3558923"),
        ("Hassan, H. B., Barakat, S. A., & Sarhan, Q. I. (2021). Survey on serverless computing. ", "Journal of Cloud Computing, 10", "(1), 39. https://doi.org/10.1186/s13677-021-00253-7"),
        ("Huang, Y.-Z., & Huang, J. X. (2026). A survey on retrieval-augmented text generation for large language models. ", "ACM Computing Surveys, 58", "(12), 1–38. https://doi.org/10.1145/3805774"),
        ("Idziorek, J., Keyes, A., Lazier, C., Perianayagam, S., Ramanathan, P., Sorenson, J. C., III, Terry, D., & Vig, A. (2023). Distributed transactions at scale in Amazon DynamoDB. In ", "2023 USENIX Annual Technical Conference (USENIX ATC 23)", " (pp. 705–717). USENIX Association. https://www.usenix.org/conference/atc23/presentation/idziorek"),
        ("Khan, W., Kumar, T., Zhang, C., Raj, K., Roy, A. M., & Luo, B. (2023). SQL and NoSQL database software architecture performance analysis and assessments—A systematic literature review. ", "Big Data and Cognitive Computing, 7", "(2), 97. https://doi.org/10.3390/bdcc7020097"),
        ("Kim, S., Hoang, Y., Yu, T. T., & Kanwar, Y. S. (2023). GeoYCSB: A benchmark framework for the performance and scalability evaluation of geospatial NoSQL databases. ", "Big Data Research, 31", ", 100368. https://doi.org/10.1016/j.bdr.2023.100368"),
        ("Kot, S., & Smołka, J. (2023). A performance analysis of a cloud database on mobile devices. ", "Journal of Computer Sciences Institute, 29", ", 360–365. https://doi.org/10.35784/jcsi.3798"),
        ("Kreuzberger, D., Kühl, N., & Hirschl, S. (2023). Machine learning operations (MLOps): Overview, definition, and architecture. ", "IEEE Access, 11", ", 31866–31879. https://doi.org/10.1109/ACCESS.2023.3262138"),
        ("Li, Z., Guo, L., Cheng, J., Chen, Q., He, B., & Guo, M. (2022). The serverless computing survey: A technical primer for design architecture. ", "ACM Computing Surveys, 54", "(10s), 1–34. https://doi.org/10.1145/3508360"),
        ("Liu, R., Park, K., Psallidas, F., Zhu, X., Mo, J., Sen, R., Interlandi, M., Karanasos, K., Tian, Y., & Camacho-Rodríguez, J. (2023). Optimizing data pipelines for machine learning in feature stores. ", "Proceedings of the VLDB Endowment, 16", "(13), 4230–4239. https://doi.org/10.14778/3625054.3625060"),
        ("Mullapudi, P. K. (2025). Serverless database architectures: A deep dive into design principles and performance considerations. ", "International Journal of Information Technology and Management Information Systems, 16", "(2), 25–35. https://doi.org/10.34218/IJITMIS_16_02_003"),
        ("Nandi, S., Shreya, M., Aatre, K., Sinha, A., & Nischitha, P. (2026). Retrieval-augmented generation (RAG): A comprehensive survey of architectures, optimization strategies, and open challenges. ", "Discover Artificial Intelligence, 6", ", 2047. https://doi.org/10.1007/s44163-026-02859-9"),
        ("Pan, J. J., Wang, J., & Li, G. (2024). Survey of vector database management systems. ", "The VLDB Journal, 33", "(5), 1591–1615. https://doi.org/10.1007/s00778-024-00864-x"),
        ("Pan, S., Luo, L., Wang, Y., Chen, C., Wang, J., & Wu, X. (2024). Unifying large language models and knowledge graphs: A roadmap. ", "IEEE Transactions on Knowledge and Data Engineering, 36", "(7), 3580–3599. https://doi.org/10.1109/TKDE.2024.3352100"),
        ("Peng, B., Zhu, Y., Liu, Y., Bo, X., Shi, H., Hong, C., Zhang, Y., & Tang, S. (2026). Graph retrieval-augmented generation: A survey. ", "ACM Transactions on Information Systems, 44", "(2), 1–52. https://doi.org/10.1145/3777378"),
        ("Semma, A. B., Ali, M., Saerozi, M., Mansur, & Kusrini. (2023). Cloud computing: Google Firebase Firestore optimization analysis. ", "Indonesian Journal of Electrical Engineering and Computer Science, 29", "(3), 1719–1728. https://doi.org/10.11591/ijeecs.v29.i3.pp1719-1728"),
        ("Wooders, S., Mo, X., Narang, A., Lin, K., Stoica, I., Hellerstein, J. M., Crooks, N., & Gonzalez, J. E. (2023). RALF: Accuracy-aware scheduling for feature store maintenance. ", "Proceedings of the VLDB Endowment, 17", "(3), 563–576. https://doi.org/10.14778/3632093.3632116"),
        ("Wu, S., Xiong, Y., Cui, Y., Wu, H., Chen, C., Yuan, Y., Huang, L., Liu, X., Kuo, T.-W., Guan, N., & Xue, C. J. (2026). Retrieval-augmented generation for natural language processing: A survey. ", "Artificial Intelligence Review, 59", ", 192. https://doi.org/10.1007/s10462-026-11605-7"),
        ("Zhang, Z.-Y., Dai, Q.-Y., Bo, X.-H., Ma, C., Li, R., Chen, X., Zhu, J.-M., Dong, Z.-H., & Wen, J.-R. (2025). A survey on the memory mechanism of large language model-based agents. ", "ACM Transactions on Information Systems, 43", "(6), 1–47. https://doi.org/10.1145/3748302"),
    ]
    for ref in refs:
        add_apa_ref(doc, ref)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_path))
    print(f"Successfully generated audited JICSA Paper DOCX: {out_path} (abstract words={len(abs_text.split())}, v2_integrated={has_v2})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--template", type=str, required=True)
    parser.add_argument("--repo-root", type=str, default="/workspace")
    parser.add_argument("--out", type=str, default="/workspace/results/BDL_Kelompok22_PaperJICSA.docx")
    parser.add_argument("--body-pt", type=float, default=12.0)
    args = parser.parse_args()
    build_paper(Path(args.template), Path(args.repo_root), Path(args.out), body_pt=args.body_pt)
