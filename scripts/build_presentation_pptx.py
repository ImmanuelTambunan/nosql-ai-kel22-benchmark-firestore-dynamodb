"""
Builder for Week 3 Presentation Deck: BDL_Kelompok22_Presentasi.pptx
====================================================================
Generates a crisp 12-slide 16:9 academic presentation deck for Kelompok 22
(12S3102 Basis Data Lanjut, Institut Teknologi Del), loading real verified
100k x 3-run numbers from results/raw/*.json and embedding all 6 publication
300 DPI charts from results/charts/*.png.

Usage (inside benchmark-runner container):
  PYTHONPATH=/workspace/data/.pydeps python scripts/build_presentation_pptx.py \
      --repo-root /workspace --out /workspace/results/BDL_Kelompok22_Presentasi.pptx
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

NAVY = RGBColor(0x1B, 0x36, 0x5D)
NAVY_DARK = RGBColor(0x0F, 0x22, 0x3D)
AMBER = RGBColor(0xE6, 0x51, 0x00)
AMBER_LIGHT = RGBColor(0xFF, 0xF8, 0xE1)
AWS_BLUE = RGBColor(0x15, 0x65, 0xC0)
AWS_LIGHT = RGBColor(0xE3, 0xF2, 0xFD)
SLATE_BG = RGBColor(0xF8, 0xFA, 0xFC)
CARD_BG = RGBColor(0xFF, 0xFF, 0xFF)
BORDER = RGBColor(0xCB, 0xD5, 0xE1)
TEXT_DARK = RGBColor(0x11, 0x18, 0x27)
TEXT_MUTED = RGBColor(0x47, 0x55, 0x69)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREEN = RGBColor(0x04, 0x78, 0x57)

FONT = "Calibri"


def set_bg(slide: Any, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header_footer(slide: Any, title: str, subtitle: str, page_num: int, total_pages: int = 12) -> None:
    set_bg(slide, SLATE_BG)
    # Top navy bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.05))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    # Accent stripe
    stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(1.05), Inches(13.333), Inches(0.05))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = AMBER
    stripe.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.12), Inches(12.2), Inches(0.85))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p1 = tf.paragraphs[0]
    r1 = p1.add_run()
    r1.text = title
    r1.font.name = FONT
    r1.font.size = Pt(24)
    r1.font.bold = True
    r1.font.color.rgb = WHITE

    p2 = tf.add_paragraph()
    r2 = p2.add_run()
    r2.text = subtitle
    r2.font.name = FONT
    r2.font.size = Pt(12.5)
    r2.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    # Bottom subtle footer
    ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.12), Inches(12.23), Inches(0.3))
    ftf = ft.text_frame
    ftf.margin_left = ftf.margin_top = ftf.margin_right = ftf.margin_bottom = 0
    fp = ftf.paragraphs[0]
    fr = fp.add_run()
    fr.text = f"Kelompok 22 — 12S3102 Basis Data Lanjut (FITE Institut Teknologi Del)  |  Firebase Firestore vs. Amazon DynamoDB          {page_num} / {total_pages}"
    fr.font.name = FONT
    fr.font.size = Pt(10)
    fr.font.color.rgb = TEXT_MUTED


def add_card(
    slide: Any,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    bullets: list[tuple[str, str]],
    border_color: RGBColor = BORDER,
    fill_color: RGBColor = CARD_BG,
    title_color: RGBColor = NAVY,
    body_color: RGBColor = TEXT_DARK,
    font_size: float = 13.0,
) -> None:
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.adjustments[0] = 0.04
    card.fill.solid()
    card.fill.fore_color.rgb = fill_color
    card.line.color.rgb = border_color
    card.line.width = Pt(1.2)

    tb = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.12), Inches(width - 0.36), Inches(height - 0.22))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    pt = tf.paragraphs[0]
    pt.space_after = Pt(6)
    rt = pt.add_run()
    rt.text = title
    rt.font.name = FONT
    rt.font.size = Pt(font_size + 2.0)
    rt.font.bold = True
    rt.font.color.rgb = title_color

    for prefix, body in bullets:
        p = tf.add_paragraph()
        p.space_after = Pt(4.5)
        if prefix:
            rp = p.add_run()
            rp.text = "• " + prefix
            rp.font.name = FONT
            rp.font.size = Pt(font_size)
            rp.font.bold = True
            rp.font.color.rgb = body_color
            rb = p.add_run()
            rb.text = body
            rb.font.name = FONT
            rb.font.size = Pt(font_size)
            rb.font.color.rgb = body_color
        else:
            rb = p.add_run()
            rb.text = "• " + body
            rb.font.name = FONT
            rb.font.size = Pt(font_size)
            rb.font.color.rgb = body_color


def add_table_slide(
    slide: Any,
    left: float,
    top: float,
    width: float,
    height: float,
    headers: list[str],
    rows: list[list[str]],
    col_widths_in: list[float],
    font_size: float = 11.5,
) -> None:
    shape = slide.shapes.add_table(1 + len(rows), len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = shape.table
    for j, w in enumerate(col_widths_in):
        tbl.columns[j].width = Inches(w)

    for j, h in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        r = p.add_run()
        r.text = h
        r.font.name = FONT
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = WHITE

    for i, rvals in enumerate(rows):
        bg = CARD_BG if i % 2 == 0 else RGBColor(0xF1, 0xF5, 0xF9)
        for j, val in enumerate(rvals):
            cell = tbl.cell(i + 1, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            r = p.add_run()
            r.text = val
            r.font.name = FONT
            r.font.size = Pt(font_size - 0.5)
            r.font.bold = (j == 0)
            r.font.color.rgb = TEXT_DARK


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def build_presentation(repo_root: Path, out_path: Path) -> None:
    raw = repo_root / "results" / "raw"
    charts = repo_root / "results" / "charts"

    ddb = load_json(raw / "dynamodb_summary.json")
    fs = load_json(raw / "firestore_summary.json")
    ds = load_json(raw / "dataset_summary.json")
    env = load_json(raw / "environment_specs.json")

    ddb_agg = {r["operation"]: r for r in ddb["aggregated"]}
    fs_agg = {r["operation"]: r for r in fs["aggregated"]}

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # -------------------------------------------------------------------------
    # SLIDE 1: COVER
    # -------------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, NAVY_DARK)

    accent_top = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.14))
    accent_top.fill.solid()
    accent_top.fill.fore_color.rgb = AMBER
    accent_top.line.fill.background()

    accent_bot = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(7.36), Inches(13.333), Inches(0.14))
    accent_bot.fill.solid()
    accent_bot.fill.fore_color.rgb = AWS_BLUE
    accent_bot.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(0.85), Inches(0.7), Inches(11.6), Inches(4.0))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = "12S3102 BASIS DATA LANJUT  •  FAKULTAS INFORMATIKA & TEKNIK ELEKTRO (FITE)  •  INSTITUT TEKNOLOGI DEL"
    r0.font.name = FONT
    r0.font.size = Pt(13)
    r0.font.bold = True
    r0.font.color.rgb = RGBColor(0xFB, 0xBF, 0x24)

    p1 = tf.add_paragraph()
    p1.space_before = Pt(22)
    p1.space_after = Pt(12)
    r1 = p1.add_run()
    r1.text = "Benchmark Basis Data NoSQL Serverless\nuntuk Kebutuhan Sistem Kecerdasan Buatan (AI)"
    r1.font.name = FONT
    r1.font.size = Pt(34)
    r1.font.bold = True
    r1.font.color.rgb = WHITE

    p2 = tf.add_paragraph()
    r2 = p2.add_run()
    r2.text = "Analisis Komparatif 8 Dimensi & Eksperimen 100.000 Record arXiv:\nFirebase Firestore vs. Amazon DynamoDB"
    r2.font.name = FONT
    r2.font.size = Pt(20)
    r2.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    # Team cards on cover
    add_card(
        s1, 0.85, 4.75, 5.55, 1.55,
        "Immanuel Alexander Tambunan (12S24034)",
        [("Penanggung Jawab Utama: ", "Amazon DynamoDB"), ("Email: ", "nuelimmanuel29@gmail.com")],
        border_color=AWS_BLUE, fill_color=RGBColor(0x1E, 0x3A, 0x5F), title_color=RGBColor(0x93, 0xC5, 0xFD), body_color=WHITE, font_size=13,
    )
    add_card(
        s1, 6.85, 4.75, 5.55, 1.55,
        "Choqy Pananda Sirait (12S24012)",
        [("Penanggung Jawab Utama: ", "Firebase Firestore"), ("Email: ", "choqypenandasirait@gmail.com")],
        border_color=AMBER, fill_color=RGBColor(0x1E, 0x3A, 0x5F), title_color=RGBColor(0xFD, 0xBA, 0x74), body_color=WHITE, font_size=13,
    )

    p_rep = s1.shapes.add_textbox(Inches(0.85), Inches(6.55), Inches(11.6), Inches(0.55))
    pr = p_rep.text_frame.paragraphs[0].add_run()
    pr.text = "Kelompok 22  |  Desember 2026  |  GitHub: github.com/ImmanuelTambunan/nosql-ai-kel22-benchmark-firestore-dynamodb"
    pr.font.name = FONT
    pr.font.size = Pt(12)
    pr.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)

    # -------------------------------------------------------------------------
    # SLIDE 2: LATAR BELAKANG & TUJUAN
    # -------------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    add_header_footer(s2, "1. Latar Belakang & Tujuan Penelitian", "Mengapa membandingkan Firebase Firestore dan Amazon DynamoDB untuk beban kerja AI?", 2)

    add_card(
        s2, 0.55, 1.35, 5.95, 5.45,
        "Mengapa NoSQL Serverless untuk AI Modern?",
        [
            ("Heterogenitas Data AI: ", "Pipeline AI memerlukan penyimpanan dokumen semi-terstruktur, dense embeddings, online feature store, knowledge graph, & memori agen LLM."),
            ("Keterbatasan RDBMS: ", "Skema dinamis, trafik inferensi bursty, & kebutuhan latensi milidetik mendorong adopsi cloud-native serverless NoSQL (Dong et al., 2024)."),
            ("Dua Kutub Filosofi Serverless: ", "Firestore (Document Store — live sync & strong consistency) vs. DynamoDB (Key-Value/Doc Hybrid — predictable single-digit ms)."),
            ("Celah Riset: ", "Belum ada benchmark terkontrol berparitas sumber daya pada korpus AI 100k + embedding yang memetakan trade-off keduanya ke pipeline AI."),
        ],
        font_size=13.5,
    )
    add_card(
        s2, 6.8, 1.35, 5.98, 5.45,
        "4 Tujuan & Kontribusi Utama Kelompok 22",
        [
            ("Sintesis 26 Literatur (2021–2026): ", "22 artikel jurnal peer-reviewed (84,6%: PVLDB, VLDBJ, IEEE TKDE/Access, ACM CSUR/TOIS), 2 paper USENIX ATC AWS, & 2 rilis resmi 2026."),
            ("Evaluasi Seimbang 8 Dimensi: ", "Dimensi 1–7 berbasis literatur mendalam + Dimensi 8 berbasis eksperimen nyata Docker Compose."),
            ("Benchmark 100.000 arXiv + 384-Dim Embedding: ", "5 operasi (Bulk Insert, Read by Key, Filter Query, Count Agg, Update) × 3 pengulangan independen."),
            ("Pemetaan 5 Kebutuhan AI & Studi Kasus: ", "Merancang arsitektur polyglot persistence untuk Real-Time Collaborative AI Research Copilot."),
        ],
        border_color=NAVY, font_size=13.5,
    )

    # -------------------------------------------------------------------------
    # SLIDE 3: SINTESIS 24 LITERATUR (4 KLASTER)
    # -------------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    add_header_footer(s3, "2. Sintesis Tinjauan Pustaka (26 Referensi Terverifikasi)", "84,6% artikel jurnal 2021–2026 (22 jurnal + 2 USENIX ATC + 2 rilis resmi 2026) — 100% DOI/URL terverifikasi", 3)

    add_card(
        s3, 0.55, 1.35, 5.95, 2.6,
        "Klaster A — Arsitektur Cloud-Native Serverless",
        [
            ("Disagregasi Komputasi-Penyimpanan: ", "Dong et al. (2024), Li et al. (2022), Barnhart et al. (2024), Mullapudi (2025)."),
            ("Divergensi Google vs. AWS: ", "Firestore live query matchers (Bell et al., 2026) vs. DynamoDB stateless routers & split-for-heat (Elhemali et al., 2022)."),
        ],
        border_color=NAVY, font_size=12.5,
    )
    add_card(
        s3, 6.8, 1.35, 5.98, 2.6,
        "Klaster B — Konsistensi CAP/PACELC & Benchmark",
        [
            ("ACID pada NoSQL Modern: ", "Transaksi 2PC tanpa global lock di DynamoDB (Idziorek et al., 2023); SLR SQL vs. NoSQL (Khan et al., 2023)."),
            ("Biaya Konsistensi & Metodologi: ", "YCSB konsistensi Cassandra/MongoDB/Redis (Ferreira et al., 2025); optimasi agregasi Firestore (Semma et al., 2023; Kot & Smołka, 2023)."),
        ],
        border_color=AWS_BLUE, font_size=12.5,
    )
    add_card(
        s3, 0.55, 4.18, 5.95, 2.65,
        "Klaster C — Vector Search, RAG, & GraphRAG",
        [
            ("Hybrid ANN Retrieval: ", "Survei Vector DBMS (Pan, Wang, & Li, 2024) & survei RAG (Huang & Huang, 2026; Wu et al., 2026; Nandi et al., 2026)."),
            ("Penalaran Multi-Hop: ", "Keterbatasan dokumen/KV untuk graf sitasi dibandingkan GraphRAG native (Peng et al., 2026; Pan et al., 2024)."),
        ],
        border_color=AMBER, font_size=12.5,
    )
    add_card(
        s3, 6.8, 4.18, 5.98, 2.65,
        "Klaster D — Online Feature Store & Memori Agen",
        [
            ("Feature Serving Real-Time: ", "MLOps (Kreuzberger et al., 2023) & latensi/freshness feature store (Liu et al., 2023; Wooders et al., 2023)."),
            ("Memori Agen LLM Berlapis: ", "Pemisahan short-term session state, episodic logs, & live UI chat (Zhang et al., 2025)."),
        ],
        border_color=GREEN, font_size=12.5,
    )

    # -------------------------------------------------------------------------
    # SLIDE 4: PERBANDINGAN ARSITEKTUR (DIMENSI 1-7)
    # -------------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    add_header_footer(s4, "3. Perbandingan Arsitektur Teknis (Dimensi 1–7)", "Kontras struktural antara Firebase Firestore (Document Store) dan Amazon DynamoDB (Key-Value/Doc Hybrid)", 4)

    add_table_slide(
        s4, 0.55, 1.32, 12.23, 5.55,
        ["Dimensi", "Firebase Firestore (Choqy)", "Amazon DynamoDB (Immanuel)"],
        [
            ["1. Tujuan", "Google Cloud (2019); live real-time sync & offline-first web/mobile (Bell et al., 2026).", "AWS (2012); latensi single-digit ms stabil hingga 89,2M req/s (Elhemali et al., 2022)."],
            ["2. Model Data", "Collections → Docs → Subcollections; maks. 1 MiB/doc; VectorValue (≤2.048 dim).", "Tables → Items (wajib PK + opsional SK); maks. 400 KB/item; atribut Biner (B)."],
            ["3. Storage & Partisi", "Spanner/Colossus + Autopilot/Slicer; range partitioning (rawan hotspot ID monoton); Paxos.", "Stateless Routers + B-tree SSD + WAL; consistent-hash PK + split-for-heat; Paxos 3-AZ."],
            ["4. Query & Indeks", "gRPC/REST fluent API; onSnapshot; Enterprise Pipelines GA Apr 2026 (JOIN subquery, full-text preview); native count() & cloud KNN.", "REST/PartiQL; GetItem/Query (wajib PK); LSI (≤5) & GSI (≤20); native ANN SearchVectors GA 5 Agt 2026 + inline filters."],
            ["5. Konsistensi & ACID", "CP (PC/EC); default Strong Consistency global; ACID multi-dok (batas 500 tulis dihapus 2023, batas 10 MiB berlaku); offline eventual.", "Tunable Read: PC/EL eventual (0,5 RCU) atau PC/EC strong (1 RCU); ACID 2PC ≤100 item / 4 MB (Idziorek et al., 2023)."],
            ["6. Skala & HA", "Serverless horizontal; aturan ramp-up 500/50/5; ~1 write/s per doc; SLA 99,999%.", "Serverless On-Demand instan / Provisioned; opsional DAX mikrodetik; TTL & Streams gratis."],
            ["7. Ekosistem & Biaya", "GCP, Vertex AI, Genkit, LangChain; biaya per doc read/write/delete (sensitif fan-out).", "AWS, boto3, SageMaker, Bedrock, LangChain; biaya per RCU (4 KB) / WCU (1 KB)."],
        ],
        [2.0, 5.11, 5.12],
        font_size=11.0,
    )

    # -------------------------------------------------------------------------
    # SLIDE 5: METODOLOGI EKSPERIMEN & DATASET 100K
    # -------------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    add_header_footer(s5, "4. Desain Eksperimen Adil & Dataset 100.000 arXiv", "Lingkungan Docker Compose terisolasi dengan paritas in-memory dan verifikasi kebenaran 100%", 5)

    add_card(
        s5, 0.55, 1.35, 5.95, 5.45,
        "Kontrol Keadilan & Spesifikasi Lingkungan",
        [
            ("Host Terverifikasi: ", f"{env['cpu_name'].strip()} ({env['cpu_cores']}C/{env['cpu_threads']}T), {env['ram_total_gb']} GB RAM, Windows 11 + WSL2, Docker 29.10.2."),
            ("Kuota Container Identik: ", "2.0 vCPU, 3,5 GiB RAM (3584m), JVM Heap -Xms512m -Xmx2560m untuk kedua DB."),
            ("Paritas Mode In-Memory: ", "DynamoDB Local (-inMemory) disetarakan dengan Firestore Emulator (intrinsik in-memory) guna menghilangkan bias fsync WSL2."),
            ("Eksekusi Sekuensial Terisolasi: ", "Hanya 1 container DB aktif per sesi uji (nol kontensi CPU/RAM) × 3 run clean-state independen."),
            ("Verifikasi Lintas DB: ", "v1: 5.000/5.000 reads ditemukan & total 484.816 pada 50 COUNT; v2 menambahkan verifikasi SHA-256 ID dokumen filter, 5 blok counterbalanced, & warmup."),
        ],
        border_color=NAVY, font_size=13.0,
    )
    add_card(
        s5, 6.8, 1.35, 5.98, 5.45,
        "Dataset AI Nyata & 5 Operasi Uji (Seed=42)",
        [
            ("Korpus Publik Asli: ", "100.000 publikasi arXiv CS/AI (2002–2026) lintas 13 kategori (cs.LG 23,5%, cs.CV 20,6%, cs.AI 13,7%, cs.CL 13,0%)."),
            ("384-Dim Dense Embeddings: ", "Model all-MiniLM-L6-v2 (ONNX fastembed), disimpan seragam sebagai 1.536 byte float32 biner (Parquet 215,26 MB, SHA-256)."),
            ("1. Bulk Insert (100.000 rec): ", "8 worker paralel (Firestore WriteBatch 400 vs. DynamoDB BatchWriteItem 25)."),
            ("2. Read by Key (5.000) & 5. Update (5.000): ", "Kunci acak identik, konsistensi kuat, pembaruan 2 field metadata."),
            ("3. Filter Query (200) & 4. Count Agg (50): ", "Filter (primary_category + year ≥ Y, limit 100) & hitung per kategori."),
        ],
        border_color=AWS_BLUE, font_size=13.0,
    )

    # -------------------------------------------------------------------------
    # SLIDE 6: HASIL — THROUGHPUT & BULK INSERT
    # -------------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    add_header_footer(s6, "5. Hasil Eksperimen: Throughput & Waktu Bulk Insert 100k", "3 pengulangan independen (Mean ± SD) pada 100.000 publikasi arXiv + 384-dim embedding", 6)

    s6.shapes.add_picture(str(charts / "fig1_throughput_comparison.png"), Inches(0.45), Inches(1.35), width=Inches(7.75))
    s6.shapes.add_picture(str(charts / "fig3_bulk_insert_time.png"), Inches(8.35), Inches(1.35), width=Inches(4.55))

    add_card(
        s6, 0.45, 5.32, 12.45, 1.62,
        "Sorotan Utama Throughput & Insert Massal",
        [
            ("Bulk Insert 100k (v1): ", f"Firestore Emulator batch 400 ({fs_agg['bulk_insert']['total_wall_seconds_mean']:.2f}±{fs_agg['bulk_insert']['total_wall_seconds_std']:.2f} s; 4.716 ops/s) lebih cepat dari DynamoDB Local batch 25 + GSI ALL ({ddb_agg['bulk_insert']['total_wall_seconds_mean']:.2f}±{ddb_agg['bulk_insert']['total_wall_seconds_std']:.2f} s; 3.293 ops/s); v2 memisahkan efek batch vs. GSI."),
            ("Polarisasi Query & COUNT: ", "DynamoDB unggul 76,3× pada Filter Query lokal (61,11 vs. 0,80 q/s) karena B-tree GSI; pada COUNT, DynamoDB lebih cepat di 24/50 kueri (≤5.432 dok) sedangkan Firestore datar ~1,1 s (titik silang 5.432–9.381 dok)."),
        ],
        border_color=AMBER, font_size=12.0,
    )

    # -------------------------------------------------------------------------
    # SLIDE 7: HASIL — LATENSI MEAN/P95/P99 & CDF
    # -------------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    add_header_footer(s7, "6. Hasil Eksperimen: Latensi Mean, p95, p99 & Kurva CDF", "Profil tail-latency memperlihatkan keunggulan indeks B-tree GSI vs. efisiensi server-side COUNT", 7)

    s7.shapes.add_picture(str(charts / "fig2_latency_percentiles.png"), Inches(0.45), Inches(1.25), width=Inches(12.4))
    s7.shapes.add_picture(str(charts / "fig4_latency_cdf.png"), Inches(0.45), Inches(4.55), width=Inches(8.5))

    add_card(
        s7, 9.1, 4.55, 3.78, 2.42,
        "Angka Kunci Tail Latency",
        [
            ("Read by Key: ", "FS 1,60 ms (p99 2,95) vs. DDB 1,74 ms (p99 3,64)."),
            ("Update: ", "FS 1,39 ms (p99 2,59) vs. DDB 1,93 ms (p99 3,34)."),
            ("Filter GSI: ", "DDB 16,39 ms (p99 24,75) vs. FS 1.250,48 ms."),
            ("Count Agg: ", "FS p95 1.355 ms vs. DDB p95 13.643 ms (10,1×!)."),
        ],
        border_color=AWS_BLUE, font_size=11.0,
    )

    # -------------------------------------------------------------------------
    # SLIDE 8: HASIL — STORAGE & MEMORY
    # -------------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    add_header_footer(s8, "7. Hasil Eksperimen: Ukuran Penyimpanan & Memori Container", "Pengukuran logis tabel/dokumen dan docker stats puncak pasca-pemuatan 100.000 record", 8)

    s8.shapes.add_picture(str(charts / "fig6_storage_memory_comparison.png"), Inches(0.55), Inches(1.4), width=Inches(8.4))
    add_card(
        s8, 9.15, 1.4, 3.65, 5.3,
        "Analisis Jejak Sumber Daya (v1 → v2)",
        [
            ("Duplikasi GSI DynamoDB: ", "Tabel utama 271,9 MiB + GSI_CategoryYear (ProjectionType=ALL) 271,9 MiB = total 543,7 MiB (hasil hitung rumus resmi)."),
            ("Catatan Indeks Firestore: ", "Estimasi v1 (279,0 MiB) hanya data dokumen; v2 menghitung data + single-field index otomatis bawaan & opsi pengecualian indeks."),
            ("Memori Container: ", "Snapshot pasca-uji v1 mencatat 2,83 GiB vs. 2,48 GiB (termasuk dinamika heap JVM); v2 mengukur puncak aktual via cgroup v2 memory.peak."),
            ("Implikasi Biaya AI: ", "Hindari ProjectionType=ALL pada GSI DynamoDB & kecualikan field vektor/abstrak dari indeks otomatis Firestore!"),
        ],
        border_color=NAVY, font_size=12.0,
    )

    # -------------------------------------------------------------------------
    # SLIDE 9: ANALISIS KRITIS — LOKAL VS LITERATUR CLOUD
    # -------------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    add_header_footer(s9, "8. Analisis Kritis: Emulator Lokal vs. Produksi Cloud", "Mengapa sebagian hasil lokal konsisten dan sebagian berbalik dibandingkan literatur cloud?", 9)

    add_table_slide(
        s9, 0.55, 1.38, 12.23, 5.45,
        ["Operasi", "Temuan Lokal (100k)", "Realitas Cloud di Literatur", "Penjelasan Teknis"],
        [
            [
                "Read by Key &\nPartial Update",
                "Selisih read v1 < SD\n(1,60±0,22 vs. 1,74±0,30 ms;\nupdate 1,39 vs. 1,93 ms)",
                "DynamoDB: rata-rata 1-digit ms rendah\n(1 KB server-side); Firestore mobile:\n92–122 ms baca / 77–128 ms update",
                "Dugaan pengaruh gRPC vs. JSON/HTTP diuji lagi via CI 95% di v2. Di cloud, latensi seluler Firestore dipicu overhead jaringan & jarak server (Elhemali et al., 2022; Kot & Smołka, 2023).",
            ],
            [
                "Filter Query\n(Cat + Year)",
                "DynamoDB 76,3× lebih cepat\n(16,39 vs. 1.250,48 ms)",
                "TIDAK SETARA DI CLOUD:\nCloud Firestore O(result_set)\nberkat composite index Spanner",
                "SQLite DynamoDB Local membangun B-tree GSI nyata O(log N + k), sedangkan Firestore Emulator tampak memindai linear O(N) seluruh koleksi (Bell et al., 2026).",
            ],
            [
                "Aggregation\nCOUNT",
                "DynamoDB menang 24/50 kueri\n(≤5.432 dok); Firestore datar ~1,1 s\n(titik silang 5.432–9.381 dok)",
                "Di cloud bergantung ukuran partisi,\nproyeksi GSI, & agregasi server-side",
                "Paginasi 1 MB DynamoDB GSI ALL melambat hanya di kategori besar (cs.LG 23.518 dok = 12,7 s; dimitigasi KEYS_ONLY di v2). Cloud Firestore memakai count() resmi / dokumen ringkasan (Semma et al., 2023).",
            ],
            [
                "Bulk Insert\n100.000 rec",
                "v1: FS batch 400 (21,23 s) vs.\nDDB batch 25 + GSI (30,67 s)\n(dua variabel tercampur)",
                "Di cloud DynamoDB On-Demand\nskalabel instan tanpa ramp-up\n500/50/5 Firestore",
                "Batch 400 (~1,1 MiB) adalah pilihan skrip (batas 500 tulis Firestore dihapus 2023, sisa batas 10 MiB). v2 menguji batch setara 25 dan DynamoDB tanpa GSI.",
            ],
        ],
        [1.9, 2.6, 2.85, 4.88],
        font_size=11.0,
    )

    # -------------------------------------------------------------------------
    # SLIDE 10: PEMETAAN 5 KEBUTUHAN PIPELINE AI
    # -------------------------------------------------------------------------
    s10 = prs.slides.add_slide(blank)
    add_header_footer(s10, "9. Pemetaan terhadap 5 Kebutuhan Pipeline AI", "Rekomendasi berbasis bukti arsitektur, literatur MLOps/RAG/Agent, dan hasil benchmark", 10)

    add_table_slide(
        s10, 0.55, 1.38, 12.23, 5.45,
        ["Tahap Pipeline AI", "Firebase Firestore", "Amazon DynamoDB", "Rekomendasi Beralasan"],
        [
            ["1. Data Latih & Metadata", "★★★★☆ (Tinggi)", "★★★☆☆ (Menengah–Tinggi)", "Firestore untuk katalog fleksibel & count() (kecualikan indeks field besar); DynamoDB + S3 untuk high-velocity ingestion."],
            ["2. Vector Search & RAG", "★★★★☆ (findNearest)", "★★★★☆ (SearchVectors GA Agt 2026)", "Keduanya kini mendukung native vector search serverless! Qdrant/Milvus tetap dipilih bila butuh portabilitas multi-cloud, tuning HNSW mendalam, atau hybrid BM25."],
            ["3. Feature Store & Inferensi", "★★☆☆☆ (Terbatas)", "★★★★★ (Sangat Tinggi)", "Amazon DynamoDB mutlak unggul: single-digit ms rendah deterministik, tunable read, On-Demand instan, & opsi DAX (Liu et al., 2023; Wooders et al., 2023)."],
            ["4. Knowledge Graph / GraphRAG", "★☆☆☆☆ (1,5/5 — Subquery)", "★★☆☆☆ (1-Hop Saja)", "Keduanya tidak menggantikan native Graph DB (Neo4j/Neptune) untuk multi-hop GraphRAG (Peng et al., 2026; Pan et al., 2024)."],
            ["5. Logging & Memori Agen AI", "★★★★☆ (Live UI)", "★★★★★ (State, TTL & Logs)", "Komplementer: Firestore untuk live chat & offline sync (onSnapshot); DynamoDB untuk checkpoints, session TTL gratis, & Streams telemetry (Zhang et al., 2025)."],
        ],
        [2.5, 2.0, 2.2, 5.53],
        font_size=11.2,
    )

    # -------------------------------------------------------------------------
    # SLIDE 11: STUDI KASUS BONUS — AI RESEARCH COPILOT
    # -------------------------------------------------------------------------
    s11 = prs.slides.add_slide(blank)
    add_header_footer(s11, "10. Studi Kasus Bonus: Real-Time Collaborative AI Research Copilot", "Arsitektur Polyglot Persistence berbasis korpus 100.000 paper arXiv yang menyatukan kekuatan keduanya", 11)

    s11.shapes.add_picture(str(charts / "fig5_hybrid_ai_architecture.png"), Inches(0.45), Inches(1.28), width=Inches(8.6))
    add_card(
        s11, 9.2, 1.28, 3.65, 5.6,
        "Justifikasi Kombinasi Hybrid",
        [
            ("Firebase Firestore: ", "Menyinkronkan catatan riset, anotasi tim, & chat agen secara live (onSnapshot + offline cache) serta vector search koleksi pribadi tim."),
            ("Amazon DynamoDB: ", "Online Feature Store preferensi peneliti, inference cache, checkpoint LangGraph ber-TTL 24 jam, log ber-TTL 30 hari via Streams, & opsi SearchVectors GA jika terpusat di AWS."),
            ("Pendamping Spesialis: ", "Qdrant/Milvus (portabilitas multi-cloud, tuning HNSW & hybrid BM25), Neo4j (multi-hop citation GraphRAG), & S3/GCS (PDF penuh >1 MiB)."),
        ],
        border_color=GREEN, font_size=12.0,
    )

    # -------------------------------------------------------------------------
    # SLIDE 12: KESIMPULAN, KENDALA, & PENUTUP
    # -------------------------------------------------------------------------
    s12 = prs.slides.add_slide(blank)
    add_header_footer(s12, "11. Kesimpulan, Kendala Nyata & Reproduktibilitas", "Ringkasan akhir Kelompok 22 — seluruh kode, data mentah, & grafik terbuka di GitHub", 12)

    add_card(
        s12, 0.55, 1.38, 6.0, 4.15,
        "Kesimpulan Utama",
        [
            ("Saling Melengkapi, Bukan Saling Meniadakan: ", "Firestore & DynamoDB menempati lapisan arsitektur AI yang berbeda secara fundamental."),
            ("Kapan Pilih Firestore: ", "Aplikasi AI kolaboratif real-time (onSnapshot), dukungan offline, katalog metadata semi-terstruktur, & RAG terpadu di ekosistem GCP/Firebase."),
            ("Kapan Pilih DynamoDB: ", "Online Feature Store, inference cache latensi stabil, agent checkpointing ber-TTL otomatis, telemetri MLOps masif, & SearchVectors terpadu di ekosistem AWS."),
            ("Polyglot Persistence: ", "Kombinasi keduanya + Vector/Graph DB spesialis memberikan fondasi paling tangguh."),
        ],
        border_color=NAVY, font_size=12.8,
    )
    add_card(
        s12, 6.8, 1.38, 5.98, 4.15,
        "Kendala Eksperimen & Solusi Nyata",
        [
            ("Izin Volume SQLite DynamoDB Local: ", "Diperbaiki lewat user root & diselaraskan ke mode -inMemory agar setara Firestore Emulator."),
            ("Lonjakan 16-Thread ONNX di WSL2: ", "Dirombak menjadi pipeline resumable per 10.000 record (threads=4, batch=64) hingga tuntas 100k dalam 23,6 menit."),
            ("Bias Metodologis v1 & Perbaikan ke v2: ", "Restart container + warmup atasi JVM warm-up, blok counterbalanced atasi efek urutan, batch 25 & GSI KEYS_ONLY/tanpa GSI, rumus penyimpanan data+indeks, & cgroup v2 memory.peak."),
            ("Keterbatasan Emulator Lokal: ", "Emulator tidak mereplikasi Paxos cloud, indeks komposit Firestore, maupun vector search (SearchVectors/findNearest) — seluruhnya dilaporkan transparan."),
        ],
        border_color=AMBER, font_size=12.8,
    )

    banner = s12.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(5.78), Inches(12.23), Inches(1.12))
    banner.adjustments[0] = 0.08
    banner.fill.solid()
    banner.fill.fore_color.rgb = NAVY
    banner.line.fill.background()
    btb = s12.shapes.add_textbox(Inches(0.8), Inches(5.9), Inches(11.7), Inches(0.88))
    btf = btb.text_frame
    btf.word_wrap = True
    bp1 = btf.paragraphs[0]
    bp1.alignment = PP_ALIGN.CENTER
    br1 = bp1.add_run()
    br1.text = "Terima Kasih — Sesi Tanya Jawab"
    br1.font.name = FONT
    br1.font.size = Pt(20)
    br1.font.bold = True
    br1.font.color.rgb = WHITE

    bp2 = btf.add_paragraph()
    bp2.alignment = PP_ALIGN.CENTER
    br2 = bp2.add_run()
    br2.text = "Repositori Reproduktibilitas: https://github.com/ImmanuelTambunan/nosql-ai-kel22-benchmark-firestore-dynamodb"
    br2.font.name = FONT
    br2.font.size = Pt(12.5)
    br2.font.color.rgb = RGBColor(0xFD, 0xBA, 0x74)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    print(f"Successfully generated 12-slide presentation: {out_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=str, default="/workspace")
    parser.add_argument("--out", type=str, default="/workspace/results/BDL_Kelompok22_Presentasi.pptx")
    args = parser.parse_args()
    build_presentation(Path(args.repo_root), Path(args.out))
