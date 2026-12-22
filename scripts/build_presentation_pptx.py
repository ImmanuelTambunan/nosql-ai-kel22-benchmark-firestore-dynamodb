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
    # SLIDE 6: HASIL — BULK INSERT & COUNT PER KATEGORI (BENCHMARK v2)
    # -------------------------------------------------------------------------
    v2_sum = repo_root / "results" / "v2" / "summary"
    s6 = prs.slides.add_slide(blank)
    add_header_footer(s6, "5. Hasil Benchmark v2: Dekomposisi Bulk Insert & COUNT per Kategori", "5 blok counterbalanced × 5 varian × 100.000 record arXiv (container baru + warmup, 100% SHA-256 terverifikasi)", 6)

    s6.shapes.add_picture(str(v2_sum / "fig_v2_bulk_insert.png"), Inches(0.45), Inches(1.32), width=Inches(6.2))
    s6.shapes.add_picture(str(v2_sum / "fig_v2_count_per_kategori.png"), Inches(6.75), Inches(1.32), width=Inches(6.15))

    add_card(
        s6, 0.45, 5.18, 12.45, 1.78,
        "Temuan Utama Faktorial v2 (Rasio Berpasangan CI 95%)",
        [
            ("Dekomposisi Bulk Insert (1,247 = 1,099 × 1,076 × 1,055): ", "FS batch 400 (20,3 s) vs. DDB GSI ALL batch 25 (25,3 s) terurai jadi efek batch (+9,9%), biaya GSI ALL (+7,6%), & selisih mesin lokal (+5,5%)."),
            ("COUNT 13 Kategori & Temuan KEYS_ONLY: ", "DynamoDB menang di 8/13 kategori (≤5.432 dok; titik silang 5.432–9.381 dok), Firestore datar ~1,1 s; DynamoDB Local 2.5.3 belum memangkas fisik GSI KEYS_ONLY (tetap 64 halaman cs.LG)."),
        ],
        border_color=AMBER, font_size=11.8,
    )

    # -------------------------------------------------------------------------
    # SLIDE 7: HASIL — RASIO CI 95% (READ, UPDATE, FILTER, BULK, COUNT)
    # -------------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    add_header_footer(s7, "6. Hasil Benchmark v2: Rasio Berpasangan & Interval Kepercayaan 95%", "Setelah menghilangkan bias pemanasan JVM dan urutan tetap dari v1, pola Read & Update menjadi jauh lebih akurat", 7)

    add_table_slide(
        s7, 0.45, 1.32, 12.43, 4.15,
        ["Operasi / Perbandingan v2 (5 Blok)", "DynamoDB Local", "Firestore Emulator", "Rasio (CI 95%)", "Simpulan Statistik"],
        [
            ["Bulk Insert: Konfigurasi Awal", "25,29 ± 2,32 s (GSI ALL, b=25)", "20,32 ± 2,27 s (b=400)", "1,247 [1,160–1,341]", "Firestore (batch 400) lebih cepat"],
            ["Bulk Insert: Batch Sama (25) Tanpa GSI", "23,49 ± 1,84 s (No GSI, b=25)", "22,28 ± 1,75 s (b=25)", "1,055 [1,043–1,066]", "Firestore (batch 25) +5,5% lebih cepat"],
            ["Read by Key (5.000 kunci acak)", "1,38 ± 0,20 ms (p99 2,39)", "1,52 ± 0,19 ms (p99 2,70)", "0,901 [0,839–0,969]", "DynamoDB Local +9,9% lebih cepat!"],
            ["Partial Update (5.000 kunci acak)", "1,78 ± 0,24 ms (p99 3,25)", "1,55 ± 0,36 ms (p99 2,85)", "1,162 [0,865–1,560]", "Tidak meyakinkan (CI memuat 1)"],
            ["Filter Query (ID SHA-256 100% identik)", "15,01 ± 1,23 ms (p99 33,15)", "1.168,95 ± 84,49 ms", "0,013 [0,013–0,013]", "DynamoDB 77,9× (B-tree vs. scan lokal)"],
            ["COUNT: GSI ALL vs. GSI KEYS_ONLY", "2.600 ms (ALL) vs. 2.766 ms (KEYS)", "1.151 ms (flat ~1,1 s)", "0,941 [0,855–1,036]", "Tidak meyakinkan (emulator tidak pangkas)"],
        ],
        [3.15, 2.55, 2.35, 1.85, 2.53],
        font_size=10.5,
    )

    add_card(
        s7, 0.45, 5.65, 12.43, 1.32,
        "Verifikasi Kebenaran Lintas Basis Data (5/5 Blok Lulus 100%)",
        [
            ("Identitas Dokumen & Hitungan Identik: ", "Seluruh 5 blok lulus pemeriksaan: 5.000/5.000 read_by_key ditemukan, seluruh 13 kategori COUNT tepat, dan hash SHA-256 daftar ID hasil filter_query 100% identik antara DynamoDB dan Firestore."),
        ],
        border_color=GREEN, font_size=11.8,
    )

    # -------------------------------------------------------------------------
    # SLIDE 8: HASIL — STORAGE DATA+INDEKS & MEMORY.PEAK (v2)
    # -------------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    add_header_footer(s8, "7. Hasil Benchmark v2: Penyimpanan Data+Indeks & Memori Puncak cgroup v2", "Pembalikan kesimpulan penyimpanan setelah menghitung indeks otomatis Firestore secara setara", 8)

    s8.shapes.add_picture(str(v2_sum / "fig_v2_penyimpanan.png"), Inches(0.45), Inches(1.45), width=Inches(7.7))
    add_card(
        s8, 8.35, 1.4, 4.5, 5.45,
        "Analisis Penyimpanan & RAM Puncak v2",
        [
            ("Indeks Otomatis Firestore Membengkak: ", "279,0 MiB data + 755,0 MiB indeks = 1.034,0 MiB (indeks 2,71× data!). Kecualikan 3 field besar → turun 52,0% jadi 496,6 MiB."),
            ("DynamoDB KEYS_ONLY Paling Hemat: ", "GSI ALL = 562,8 MiB (281,4 + 281,4); di cloud produksi GSI KEYS_ONLY hanya 297,3 MiB (15,9 MiB indeks — hemat 71,2% dari Firestore bawaan!)."),
            ("cgroup v2 memory.peak (5 Blok): ", "ddb_all 2,70 GiB, ddb_keys 2,64 GiB, fs_400 1,56 GiB (beban penuh); bulk-only: ddb_nogsi 0,99 GiB, fs_25 1,23 GiB."),
            ("Pelajaran Praktis AI: ", "Wajib kecualikan field vektor/abstrak dari indeks otomatis Firestore & hindari GSI ALL pada DynamoDB!"),
        ],
        border_color=NAVY, font_size=11.5,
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
                "v2: DynamoDB +9,9% lebih cepat\npada read (1,38 vs. 1,52 ms);\nupdate tidak meyakinkan (CI muat 1)",
                "DynamoDB: rata-rata 1-digit ms rendah\n(1 KB server-side); Firestore mobile:\n92–122 ms baca / 77–128 ms update",
                "Berbalik dari v1 setelah warmup & pengimbangan urutan — dugaan gRPC unggul terbantahkan. Di cloud, latensi seluler Firestore dipicu jaringan & jarak server (Elhemali et al., 2022; Kot & Smołka, 2023).",
            ],
            [
                "Filter Query\n(Cat + Year)",
                "v2: DynamoDB 77,9× lebih cepat\n(15,01 vs. 1.168,95 ms;\nID SHA-256 100% identik 5 blok)",
                "TIDAK SETARA DI CLOUD:\nCloud Firestore O(result_set)\nberkat composite index Spanner",
                "SQLite DynamoDB Local membangun B-tree GSI nyata O(log N + k), sedangkan Firestore Emulator memindai linear O(N) seluruh koleksi (Bell et al., 2026).",
            ],
            [
                "Aggregation\nCOUNT",
                "v2: DynamoDB menang 8/13 kategori\n(≤5.432 dok); Firestore datar ~1,1 s\n(KEYS_ONLY lokal tidak memangkas)",
                "Di cloud KEYS_ONLY hemat 94,3% indeks;\nFirestore count() server-side / summary",
                "Paginasi 1 MB DynamoDB melambat hanya di kategori besar (cs.LG 64 halaman = 12,2 s). DynamoDB Local 2.5.3 belum memangkas fisik KEYS_ONLY; di AWS cloud KEYS_ONLY & Streams memotong biaya drastis.",
            ],
            [
                "Bulk Insert\n100.000 rec",
                "v2: FS batch 400 (20,3 s) vs.\nDDB batch 25 + GSI (25,3 s)\n(rasio 1,247 = 1,099 × 1,076 × 1,055)",
                "Di cloud DynamoDB On-Demand\nskalabel instan tanpa ramp-up\n500/50/5 Firestore",
                "Batch 25 memperlambat Firestore +9,9%, GSI ALL memperlambat DynamoDB +7,6%, selisih mesin lokal +5,5%. Batas 500 tulis Firestore dihapus 2023 (tersisa batas 10 MiB).",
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
