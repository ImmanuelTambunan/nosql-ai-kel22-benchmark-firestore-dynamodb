"""
Builder for Deliverable 1: BDL_Kelompok22_Laporan.docx (v2-ready & Audited)
===========================================================================
Generates the complete Indonesian-language Final Benchmark Report for
Kelompok 22 (12S3102 Basis Data Lanjut, Institut Teknologi Del):
  - A4 paper, Times New Roman 12 pt, 1.5 line spacing, APA 7th citations
  - Incorporates ALL factual, bibliographic, and methodological corrections
    (DynamoDB Vector Search GA Aug 2026, Firestore Enterprise Pipelines GA Apr 2026,
     Firestore 500-write limit removal, Semma et al. 5 authors, Kot & Smolka exact
     numbers, Elhemali exact phrasing, Ferreira scope, COUNT per-category analysis,
     7-point Limitations Subbab 4.7, honest AI disclosure, cropped screenshots)
  - Automatically integrates Benchmark v2 results (`results/v2/summary/`) when
    available, while preserving full v1 3-run documentation & v1->v2 evolution.

Usage (inside benchmark-runner container):
  PYTHONPATH=/workspace/data/.pydeps python scripts/build_report_docx.py \
      --repo-root /workspace --out /workspace/results/BDL_Kelompok22_Laporan.docx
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

NAVY = RGBColor(0x1B, 0x36, 0x5D)
DARK_TEXT = RGBColor(0x1F, 0x29, 0x37)
MUTED = RGBColor(0x4B, 0x55, 0x63)

NAVY_HEX = "1B365D"
LIGHT_BG_HEX = "F1F5F9"
ZEBRA_HEX = "F8FAFC"
BORDER_HEX = "CBD5E1"


def set_cell_shading(cell: Any, fill_hex: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))


def set_cell_margins(cell: Any, top: int = 70, bottom: int = 70, left: int = 100, right: int = 100) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_horizontal_borders(table: Any, color: str = BORDER_HEX) -> None:
    tblPr = table._tbl.tblPr
    tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="10" w:space="0" w:color="{NAVY_HEX}"/>'
            f'<w:bottom w:val="single" w:sz="10" w:space="0" w:color="{NAVY_HEX}"/>'
            f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
            f'<w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>'
            f'</w:tblBorders>'
        )
    )


def set_repeat_header(row: Any) -> None:
    row._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))


def prevent_row_split(row: Any) -> None:
    row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))


def add_page_number_footer(section: Any) -> None:
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r1 = p.add_run("Kelompok 22 — 12S3102 Basis Data Lanjut (Institut Teknologi Del)   |   Halaman ")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(9.5)
    r1.font.color.rgb = MUTED
    p._p.append(parse_xml(r'<w:fldSimple %s w:instr="PAGE"/>' % nsdecls("w")))


def configure_document() -> Document:
    doc = Document()
    for sec in doc.sections:
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(2.5)
        sec.bottom_margin = Cm(2.5)
        sec.left_margin = Cm(2.5)
        sec.right_margin = Cm(2.5)
        sec.different_first_page_header_footer = True
        add_page_number_footer(sec)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.font.color.rgb = DARK_TEXT
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.space_before = Pt(0)
    return doc


def add_h1(doc: Document, text: str, page_break_before: bool = False) -> None:
    if page_break_before:
        doc.add_page_break()
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)
    r.font.bold = True
    r.font.color.rgb = NAVY
    p._p.get_or_add_pPr().append(
        parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="4" w:color="{NAVY_HEX}"/></w:pBdr>')
    )


def add_h2(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12.5)
    r.font.bold = True
    r.font.color.rgb = NAVY


def add_h3(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    r.font.bold = True
    r.font.italic = True
    r.font.color.rgb = DARK_TEXT


def add_body(doc: Document, text: str, bold_prefix: str | None = None, align_justify: bool = True) -> None:
    p = doc.add_paragraph()
    if align_justify:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(6)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(12)
        rb.font.bold = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)


def add_bullet(doc: Document, text: str, bold_prefix: str | None = None) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.35
    p.paragraph_format.space_after = Pt(3)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(12)
        rb.font.bold = True
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)


def add_code_block(doc: Document, title: str, code_text: str) -> None:
    p_lbl = doc.add_paragraph()
    p_lbl.paragraph_format.space_before = Pt(6)
    p_lbl.paragraph_format.space_after = Pt(2)
    p_lbl.paragraph_format.keep_with_next = True
    rl = p_lbl.add_run(title)
    rl.font.name = "Times New Roman"
    rl.font.size = Pt(10.5)
    rl.font.bold = True
    rl.font.color.rgb = NAVY

    lines = code_text.strip().splitlines()
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, LIGHT_BG_HEX)
    set_cell_margins(cell, top=80, bottom=80, left=120, right=120)
    p = cell.paragraphs[0]
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_after = Pt(0)
    rc = p.add_run("\n".join(lines))
    rc.font.name = "Consolas"
    rc.font.size = Pt(7.6 if len(lines) > 35 else 8.5)
    rc.font.color.rgb = DARK_TEXT
    if len(lines) <= 25:
        prevent_row_split(tbl.rows[0])

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def add_styled_table(
    doc: Document,
    caption: str,
    headers: list[str],
    rows: list[list[str]],
    col_widths_cm: list[float] | None = None,
    font_size_pt: float = 9.5,
    right_align_cols: set[int] | None = None,
) -> None:
    p_cap = doc.add_paragraph()
    p_cap.paragraph_format.space_before = Pt(8)
    p_cap.paragraph_format.space_after = Pt(4)
    p_cap.paragraph_format.keep_with_next = True
    rc = p_cap.add_run(caption)
    rc.font.name = "Times New Roman"
    rc.font.size = Pt(11)
    rc.font.bold = True
    rc.font.color.rgb = NAVY

    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_horizontal_borders(tbl)

    hdr_row = tbl.rows[0]
    set_repeat_header(hdr_row)
    prevent_row_split(hdr_row)
    for j, h in enumerate(headers):
        cell = hdr_row.cells[j]
        set_cell_shading(cell, NAVY_HEX)
        set_cell_margins(cell, top=75, bottom=75, left=75, right=75)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if (right_align_cols and j in right_align_cols) else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.1
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.font.name = "Times New Roman"
        r.font.size = Pt(font_size_pt)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for i, row_vals in enumerate(rows):
        row = tbl.rows[i + 1]
        prevent_row_split(row)
        bg = ZEBRA_HEX if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row_vals):
            cell = row.cells[j]
            if bg != "FFFFFF":
                set_cell_shading(cell, bg)
            set_cell_margins(cell, top=55, bottom=55, left=75, right=75)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if (right_align_cols and j in right_align_cols) else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            r.font.name = "Times New Roman"
            r.font.size = Pt(font_size_pt)
            if j == 0:
                r.font.bold = True

    if col_widths_cm:
        for row in tbl.rows:
            for j, w in enumerate(col_widths_cm):
                row.cells[j].width = Cm(w)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def add_figure(doc: Document, img_path: Path, caption: str, width_inches: float = 6.0) -> None:
    if not img_path.exists():
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(8)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Inches(width_inches))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(10)
    p_cap.paragraph_format.line_spacing = 1.15
    rc = p_cap.add_run(caption)
    rc.font.name = "Times New Roman"
    rc.font.size = Pt(10.5)
    rc.font.italic = True
    rc.font.color.rgb = MUTED


def add_apa_reference(doc: Document, parts: tuple[str, str, str]) -> None:
    prefix, italic_part, suffix = parts
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.left_indent = Cm(1.27)
    p.paragraph_format.first_line_indent = Cm(-1.27)
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.space_after = Pt(5)
    for txt, is_ital in ((prefix, False), (italic_part, True), (suffix, False)):
        if txt:
            r = p.add_run(txt)
            r.font.name = "Times New Roman"
            r.font.size = Pt(11)
            r.font.italic = is_ital


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def load_csv_rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def build_report(repo_root: Path, out_path: Path) -> None:
    raw_dir = repo_root / "results" / "raw"
    charts_dir = repo_root / "results" / "charts"
    ss_dir = repo_root / "docs" / "screenshots"
    v1_cnt_dir = repo_root / "results" / "v1_count_per_kategori"
    v2_sum_dir = repo_root / "results" / "v2" / "summary"

    ddb = load_json(raw_dir / "dynamodb_summary.json")
    fs = load_json(raw_dir / "firestore_summary.json")
    ds = load_json(raw_dir / "dataset_summary.json")
    env = load_json(raw_dir / "environment_specs.json")
    v1_count_rows = load_csv_rows(v1_cnt_dir / "count_per_kategori_run3.csv")

    has_v2 = (v2_sum_dir / "operasi.csv").exists() and (v2_sum_dir / "rasio.csv").exists()
    v2_ops = load_csv_rows(v2_sum_dir / "operasi.csv") if has_v2 else []
    v2_ratios = load_csv_rows(v2_sum_dir / "rasio.csv") if has_v2 else []
    v2_storage = load_csv_rows(v2_sum_dir / "penyimpanan.csv") if has_v2 else []
    v2_mem = load_csv_rows(v2_sum_dir / "memori_puncak.csv") if has_v2 else []
    v2_chk = load_csv_rows(v2_sum_dir / "pemeriksaan.csv") if has_v2 else []

    ddb_agg = {r["operation"]: r for r in ddb["aggregated"]}
    fs_agg = {r["operation"]: r for r in fs["aggregated"]}

    doc = configure_document()

    # =========================================================================
    # HALAMAN JUDUL
    # =========================================================================
    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.space_before = Pt(18)
    p_inst.paragraph_format.space_after = Pt(4)
    r = p_inst.add_run(
        "INSTITUT TEKNOLOGI DEL\nFAKULTAS INFORMATIKA DAN TEKNIK ELEKTRO (FITE)\nMATA KULIAH 12S3102 — BASIS DATA LANJUT"
    )
    r.font.name = "Times New Roman"
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = NAVY

    p_line = doc.add_paragraph()
    p_line.paragraph_format.space_before = Pt(4)
    p_line.paragraph_format.space_after = Pt(28)
    p_line._p.get_or_add_pPr().append(
        parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="16" w:space="4" w:color="{NAVY_HEX}"/></w:pBdr>')
    )

    p_label = doc.add_paragraph()
    p_label.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_label.paragraph_format.space_after = Pt(10)
    rl = p_label.add_run("LAPORAN TUGAS PROYEK AKHIR (PENGGANTI PRAKTIKUM UAS)")
    rl.font.name = "Times New Roman"
    rl.font.size = Pt(12)
    rl.font.bold = True
    rl.font.color.rgb = MUTED

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.line_spacing = 1.25
    p_title.paragraph_format.space_after = Pt(18)
    rt = p_title.add_run(
        "Analisis Komparatif dan Benchmark Basis Data NoSQL Serverless\n"
        "Firebase Firestore dan Amazon DynamoDB\n"
        "untuk Kebutuhan Sistem Kecerdasan Buatan (AI)"
    )
    rt.font.name = "Times New Roman"
    rt.font.size = Pt(17)
    rt.font.bold = True
    rt.font.color.rgb = NAVY

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(28)
    rs = p_sub.add_run("Kelompok 22")
    rs.font.name = "Times New Roman"
    rs.font.size = Pt(14)
    rs.font.bold = True

    add_styled_table(
        doc,
        "Identitas Anggota Kelompok 22 dan Pembagian Peran Utama",
        ["No", "Nama Lengkap", "NIM", "Email", "Penanggung Jawab Utama"],
        [
            ["1", "Immanuel Alexander Tambunan", "12S24034", "nuelimmanuel29@gmail.com", "Amazon DynamoDB (Dimensi 1–7, skrip & pengujian DynamoDB, orkestrasi Docker/Git)"],
            ["2", "Choqy Pananda Sirait", "12S24012", "choqypenandasirait@gmail.com", "Firebase Firestore (Dimensi 1–7, validasi fakta & skrip Firestore, kurasi Mendeley)"],
        ],
        col_widths_cm=[1.0, 4.3, 2.2, 4.0, 4.5],
        font_size_pt=9.5,
    )

    p_repo = doc.add_paragraph()
    p_repo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_repo.paragraph_format.space_before = Pt(16)
    p_repo.paragraph_format.space_after = Pt(36)
    rr1 = p_repo.add_run("Repositori GitHub (Reproduktibilitas Eksperimen):\n")
    rr1.font.bold = True
    rr1.font.size = Pt(11)
    rr2 = p_repo.add_run("https://github.com/ImmanuelTambunan/nosql-ai-kel22-benchmark-firestore-dynamodb")
    rr2.font.name = "Consolas"
    rr2.font.size = Pt(10)
    rr2.font.color.rgb = NAVY

    p_foot = doc.add_paragraph()
    p_foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_foot.paragraph_format.space_before = Pt(28)
    rf = p_foot.add_run("PROGRAM STUDI S1 SISTEM INFORMASI\nINSTITUT TEKNOLOGI DEL — LAGUBOTI, TOBA\nDESEMBER 2026")
    rf.font.name = "Times New Roman"
    rf.font.size = Pt(12)
    rf.font.bold = True
    rf.font.color.rgb = NAVY

    # =========================================================================
    # BAB 1: PENDAHULUAN DAN TUJUAN
    # =========================================================================
    add_h1(doc, "BAB 1. PENDAHULUAN DAN TUJUAN", page_break_before=True)

    add_h2(doc, "1.1 Latar Belakang")
    add_body(
        doc,
        "Sistem kecerdasan buatan (AI) modern—mulai dari mesin rekomendasi waktu nyata, Retrieval-Augmented Generation (RAG), hingga agen otonom berbasis Large Language Model (LLM)—menangani beragam bentuk data dalam satu alur kerja. Katalog metadata semi-terstruktur dengan skema berubah-ubah, vektor embedding berdimensi tinggi, vektor fitur untuk inferensi berlatensi rendah, jejaring relasi entitas, serta memori percakapan agen menuntut karakteristik penyimpanan yang berbeda-beda (Kreuzberger et al., 2023; Pan, Wang, & Li, 2024; Zhang et al., 2025). Basis data relasional konvensional tetap unggul pada integritas referensial dan join multi-tabel, tetapi sering menghadapi kendala elastisitas saat menerima lonjakan trafik tak menentu (bursty) atau melayani pembacaan kunci terdistribusi skala besar (Khan et al., 2023; Dong et al., 2024)."
    )
    add_body(
        doc,
        "Di ranah basis data NoSQL modern, model cloud-native serverless berkembang pesat karena memisahkan lapisan perutean komputasi dan penyimpanan sehingga tim rekayasa terbebas dari manajemen klaster manual maupun kapasitas menganggur (Li et al., 2022; Mullapudi, 2025). Kelompok 22 memilih dua basis data NoSQL serverless terkemuka yang mewakili dua kategori dan filosofi rekayasa berbeda: Firebase Firestore (kategori Document Store, Google Cloud) dan Amazon DynamoDB (kategori Key-Value & Document Hybrid, AWS). Perkembangan mutakhir hingga 2026—termasuk dukungan Pipelines/JOIN pada Firestore Enterprise (Chen & Nguyen, 2026) serta hadirnya native vector search melalui operasi SearchVectors pada Amazon DynamoDB sejak Agustus 2026 (Amazon Web Services, 2026)—menjadikan perbandingan sistematis antara keduanya semakin relevan bagi perancangan arsitektur AI."
    )

    add_h2(doc, "1.2 Rumusan Tujuan dan Ruang Lingkup")
    add_body(doc, "Sesuai pedoman tugas proyek akhir mata kuliah 12S3102 Basis Data Lanjut, laporan ini bertujuan untuk:")
    add_bullet(doc, "Menyusun profil teknis yang setara dan akurat bagi Firebase Firestore serta Amazon DynamoDB pada tujuh dimensi kajian literatur berdasarkan 24 publikasi ilmiah terverifikasi (2021–2026) dan dokumentasi rilis resmi terkini hingga 2026.")
    add_bullet(doc, "Merancang dan mengeksekusi eksperimen benchmark lokal yang dapat direproduksi melalui Docker Compose terhadap korpus AI nyata sebanyak 100.000 publikasi arXiv CS/AI beserta 100.000 vektor embedding 384 dimensi (all-MiniLM-L6-v2).")
    add_bullet(doc, "Menganalisis hasil eksperimen secara kritis—termasuk pemisahan antara efek API/model data dan artefak emulator lokal dibandingkan laporan produksi cloud (Bell et al., 2026; Elhemali et al., 2022; Kot & Smołka, 2023; Semma et al., 2023).")
    add_bullet(doc, "Memetakan kesesuaian kedua basis data terhadap lima kebutuhan pipeline AI serta merumuskan arsitektur polyglot persistence pada studi kasus Real-Time Collaborative AI Research Copilot.")

    # =========================================================================
    # BAB 2: PROFIL LENGKAP BASIS DATA (DIMENSI 1-7)
    # =========================================================================
    add_h1(doc, "BAB 2. PROFIL LENGKAP BASIS DATA (DIMENSI 1–7)", page_break_before=True)

    add_h2(doc, "2.1 Firebase Firestore (Penanggung Jawab: Choqy Pananda Sirait — 12S24012)")

    add_h3(doc, "Dimensi 1 — Tujuan dan Latar Belakang")
    add_body(
        doc,
        "Firebase Firestore (Cloud Firestore) adalah basis data dokumen NoSQL fully managed dan serverless yang dikembangkan Google Cloud serta dirilis secara umum pada 2019 sebagai penerus Firebase Realtime Database (RTDB) dan Google Cloud Datastore. Firestore dirancang untuk mengatasi keterbatasan struktur pohon JSON tunggal pada RTDB melalui kueri terindeks yang ekspresif, konsistensi kuat lintas wilayah, sinkronisasi klien waktu nyata (live queries), dan kemampuan offline-first untuk aplikasi web serta seluler (Bell et al., 2026; Kot & Smołka, 2023)."
    )

    add_h3(doc, "Dimensi 2 — Model Data")
    add_body(
        doc,
        "Firestore mengadopsi model dokumen hierarkis berpola Collections → Documents → Subcollections dengan sifat schema-flexible (Khan et al., 2023). Tipe data mencakup String, Integer 64-bit, Double 64-bit, Boolean, Timestamp, GeoPoint, Bytes, Reference, Array, Map bersarang, serta tipe khusus VectorValue hingga 2.048 dimensi pada layanan Cloud Firestore. Batas maksimum ukuran satu dokumen ditetapkan 1 MiB dengan kedalaman subcollection hingga 100 tingkat."
    )

    add_h3(doc, "Dimensi 3 — Struktur Penyimpanan dan Arsitektur")
    add_body(
        doc,
        "Pada layanan produksi Google Cloud, Firestore memanfaatkan infrastruktur penyimpanan terdistribusi (Cloud Spanner dan Colossus) yang dipadukan dengan lapisan pemadanan kueri waktu nyata (live database engine) serta orkestrator beban otomatis Autopilot dan Slicer (Bell et al., 2026; Dong et al., 2024). Dokumen dan indeks diurutkan secara leksikografis dalam range tablets; penggunaan ID dokumen monoton (seperti timestamp) berisiko memicu hotspotting sehingga ID acak direkomendasikan. Replikasi sinkron lintas zona/wilayah menggunakan konsensus Paxos dan TrueTime, sehingga waktu eksekusi kueri terindeks di produksi sebanding dengan ukuran result set."
    )

    add_h3(doc, "Dimensi 4 — Bahasa Query dan API")
    add_body(
        doc,
        "Firestore diakses melalui fluent SDK berbasis gRPC (Python, Node.js, Java, Go) dan WebChannel/REST (Web/Mobile), mendukung filter kesetaraan, rentang, array-contains, paginasi kursor, serta real-time snapshot listeners (onSnapshot) (Bell et al., 2026). Setiap atribut secara bawaan diindeks otomatis (single-field index, dapat dikecualikan untuk hemat ruang), sedangkan filter multi-atribut memakai composite index. Di sisi agregasi, dokumentasi resmi Cloud Firestore menyediakan agregasi sisi server count(), sum(), dan avg() tanpa mentransfer isi dokumen ke klien, serta pencarian vektor KNN (findNearest) di lingkungan cloud. Secara historis, mode klasik Native tidak mendukung join maupun pencarian full-text; namun sejak rilis GA Firestore Pipelines pada April 2026, Firestore Enterprise Edition telah mendukung JOIN berbasis correlated subqueries, sementara full-text search dan kueri geospasial tersedia dalam tahap pratinjau publik (Chen & Nguyen, 2026). Perlu dicatat bahwa Firebase Emulator lokal yang diuji dalam eksperimen ini menggunakan API Native klasik dan belum menjalankan mesin Enterprise Pipelines."
    )

    add_h3(doc, "Dimensi 5 — Konsistensi dan Transaksi")
    add_body(
        doc,
        "Dalam klasifikasi CAP dan PACELC, Cloud Firestore produksi tergolong CP (PC/EC) dengan jaminan Strong Consistency (external consistency) secara bawaan bahkan pada konfigurasi multi-region (Ahmed et al., 2023; Bell et al., 2026). SDK web/seluler menyediakan local persistence cache agar klien tetap berfungsi offline lalu menyinkronkan perubahan secara eventual saat terhubung kembali. Firestore mendukung transaksi ACID multi-dokumen; berdasarkan catatan rilis resmi Cloud Firestore (Maret 2023), batas lama 500 operasi penulisan per Commit/transaksi telah dihapus, tetapi batas ukuran permintaan maksimum (10 MiB) serta batas durasi transaksi (270 detik) tetap berlaku. Pada skrip benchmark kami, ukuran batch 400 dokumen (~1,1 MiB) merupakan pilihan konfigurasi skrip agar berada jauh di bawah batas payload 10 MiB."
    )

    add_h3(doc, "Dimensi 6 — Skalabilitas dan Ketersediaan")
    add_body(
        doc,
        "Firestore menskalakan partisi secara horizontal tanpa konfigurasi klaster manual (Hassan et al., 2021; Mullapudi, 2025). Layanan ini menerapkan pedoman peningkatan trafik bertahap (aturan 500/50/5) untuk menghindari throttling saat auto-splitter memecah partisi (Bell et al., 2026), serta batas sekitar 1 penulisan berkelanjutan per detik pada satu dokumen tunggal yang sama. SLA ketersediaan mencapai 99,99% (regional) dan 99,999% (multi-region), dilengkapi Point-in-Time Recovery (PITR) serta Time-to-Live (TTL)."
    )

    add_h3(doc, "Dimensi 7 — Ekosistem dan Operasional")
    add_body(
        doc,
        "Firestore adalah layanan proprietary Google Cloud Platform dengan ekosistem Python (google-cloud-firestore), Vertex AI, Firebase Genkit, dan konektor LangChain. Model biaya dihitung berdasarkan jumlah document reads, writes, deletes, kapasitas penyimpanan (data + entri indeks otomatis), dan egress jaringan. Penelitian Semma et al. (2023) menguji strategi optimasi agregasi berbasis sisi klien dan Cloud Functions melalui pemeliharaan dokumen ringkasan untuk menekan jumlah pembacaan dokumen serta ukuran payload respons di Cloud Firestore."
    )

    add_h2(doc, "2.2 Amazon DynamoDB (Penanggung Jawab: Immanuel Alexander Tambunan — 12S24034)")

    add_h3(doc, "Dimensi 1 — Tujuan dan Latar Belakang")
    add_body(
        doc,
        "Amazon DynamoDB adalah basis data NoSQL serverless berorientasi key-value dan dokumen yang diluncurkan Amazon Web Services (AWS) pada 2012, berakar dari sistem Dynamo (2007) untuk menjawab tuntutan skala ekstrem e-commerce Amazon. Tujuan arsitektural intinya ialah menghadirkan latensi rata-rata satu digit milidetik yang rendah (low single-digit milliseconds pada item 1 KB diukur di sisi layanan) secara konsisten pada skala beban berapa pun—terbukti melayani puncak hingga 89,2 juta permintaan per detik pada Amazon Prime Day (Elhemali et al., 2022)."
    )

    add_h3(doc, "Dimensi 2 — Model Data")
    add_body(
        doc,
        "DynamoDB menyusun data sebagai Tables → Items → Attributes. Atribut non-kunci bersifat schema-less, tetapi setiap tabel mewajibkan deklarasi Primary Key berupa Partition Key (PK) atau kunci komposit PK + Sort Key (SK) yang dirancang mengikuti pola akses (access-pattern-driven / single-table design). Tipe data meliputi skalar String (S), Number (N), Binary (B—efisien untuk vektor embedding float32 biner), himpunan (SS, NS, BS), serta struktur bersarang List (L) dan Map (M). Batas maksimum satu item adalah 400 KB sehingga berkas media atau PDF berukuran besar umumnya disimpan di Amazon S3."
    )

    add_h3(doc, "Dimensi 3 — Struktur Penyimpanan dan Arsitektur")
    add_body(
        doc,
        "Arsitektur DynamoDB menerapkan disagregasi komputasi-penyimpanan (Dong et al., 2024; Elhemali et al., 2022): Stateless Request Routers mengautentikasi permintaan dan meneruskannya lewat cache metadata menuju Storage Nodes berbasis B-tree di atas SSD lokal dengan write-ahead replication log. Partisi horizontal dilakukan melalui consistent hashing atas PK (terurut menurut SK di dalam partisi) dengan replikasi tiga arah lintas tiga Availability Zones (AZ) berbasis konsensus Paxos. Untuk menahan hot partition, DynamoDB memadukan Global Admission Control (GAC), Adaptive Capacity, dan pemecahan partisi berbasis beban trafik (split-for-heat)."
    )

    add_h3(doc, "Dimensi 4 — Bahasa Query dan API")
    add_body(
        doc,
        "Interaksi dilakukan melalui REST/JSON over HTTPS lewat AWS SDK (boto3 di Python) dan dukungan bahasa kueri PartiQL. Operasi inti mencakup GetItem, PutItem, UpdateItem (atomic counters), DeleteItem, BatchGetItem (maks. 100 item), BatchWriteItem (maks. 25 item), Query (wajib kesetaraan PK), dan Scan. Indeks sekunder terdiri atas Local Secondary Index (LSI, maks. 5) dan Global Secondary Index (GSI, default maks. 20, mendukung proyeksi ALL, INCLUDE, atau KEYS_ONLY). DynamoDB tidak menyediakan join maupun agregasi analitik sisi server (Select='COUNT' tetap mengevaluasi halaman 1 MB secara berpaginasi). Namun, pembaruan besar hadir pada 5 Agustus 2026 ketika AWS merilis native vector search secara umum (GA) untuk Amazon DynamoDB melalui Vector Indexes dan operasi API SearchVectors berbasis Approximate Nearest Neighbor (ANN) beserta inline metadata filtering (Amazon Web Services, 2026). Perlu dicatat bahwa runtime amazon/dynamodb-local yang diuji secara lokal belum menyertakan endpoint SearchVectors."
    )

    add_h3(doc, "Dimensi 5 — Konsistensi dan Transaksi")
    add_body(
        doc,
        "DynamoDB menyediakan tunable read consistency per operasi (Elhemali et al., 2022). Pembacaan bawaan bersifat Eventually Consistent (PC/EL, biaya 0,5 RCU) agar dapat dilayani replika mana pun dengan latensi rendah, sementara ConsistentRead=True (PC/EC, biaya 1 RCU) mengarahkan pembacaan ke Paxos leader. Secara umum pada basis data NoSQL terdistribusi (seperti diuji Ferreira et al., 2025 pada Cassandra, MongoDB, dan Redis menggunakan YCSB), peningkatan tingkat konsistensi dari eventual menuju strong menimbulkan biaya latensi dan penurunan throughput yang signifikan—sehingga fleksibilitas tunable read menjadi nilai tambah operasional penting. Untuk transaksi multi-item, DynamoDB mendukung ACID lintas-item/tabel (TransactWriteItems/TransactGetItems hingga 100 item atau 4 MB) memakai two-phase commit berbasis timestamp ordering tanpa lock manager global (Idziorek et al., 2023)."
    )

    add_h3(doc, "Dimensi 6 — Skalabilitas dan Ketersediaan")
    add_body(
        doc,
        "DynamoDB menyediakan mode kapasitas On-Demand (elastis instan pay-per-request untuk trafik AI fluktuatif) dan Provisioned + Auto Scaling, dilengkapi lapisan in-memory cache terkelola DynamoDB Accelerator (DAX). Ketersediaan dijamin SLA 99,99% (regional) hingga 99,999% (Global Tables active-active), PITR 35 hari, DynamoDB Streams untuk pemrosesan event-driven, dan penghapusan otomatis tanpa biaya tulis melalui Time-to-Live (TTL)."
    )

    add_h3(doc, "Dimensi 7 — Ekosistem dan Operasional")
    add_body(
        doc,
        "DynamoDB bersifat proprietary di ekosistem AWS dengan integrasi erat ke boto3, AWS Lambda, Amazon SageMaker Feature Store, Amazon Bedrock, dan LangChain/LangGraph. Biaya dihitung per Read/Write Request Units (blok 4 KB untuk baca, 1 KB untuk tulis) ditambah penyimpanan tabel dan GSI. Pilihan proyeksi GSI berdampak langsung pada biaya penyimpanan dan tulis: ProjectionType=ALL menggandakan ukuran seluruh atribut (termasuk vektor embedding), sedangkan KEYS_ONLY hanya menyimpan kunci."
    )

    # =========================================================================
    # BAB 3: TABEL PERBANDINGAN 8 DIMENSI
    # =========================================================================
    add_h1(doc, "BAB 3. PERBANDINGAN KOMPREHENSIF 8 DIMENSI", page_break_before=True)
    add_body(
        doc,
        "Tabel 1 menyajikan perbandingan setara Firebase Firestore dan Amazon DynamoDB pada delapan dimensi benchmark, memadukan fakta arsitektur termutakhir hingga Desember 2026 (Dimensi 1–7) dengan ringkasan temuan eksperimen 100.000 record arXiv (Dimensi 8)."
    )

    dim8_fs = (
        f"v1 (3 run): Bulk 100k {fs_agg['bulk_insert']['total_wall_seconds_mean']:.2f}±{fs_agg['bulk_insert']['total_wall_seconds_std']:.2f} s "
        f"(batch 400); Read {fs_agg['read_by_key']['latency_mean_ms_mean']:.2f} ms; Filter {fs_agg['filter_query']['latency_mean_ms_mean']:.0f} ms (scan emulator); "
        f"COUNT ~1,1 s datar di 13 kategori; Update {fs_agg['partial_update']['latency_mean_ms_mean']:.2f} ms."
    )
    dim8_ddb = (
        f"v1 (3 run): Bulk 100k {ddb_agg['bulk_insert']['total_wall_seconds_mean']:.2f}±{ddb_agg['bulk_insert']['total_wall_seconds_std']:.2f} s "
        f"(GSI ALL, batch 25); Read {ddb_agg['read_by_key']['latency_mean_ms_mean']:.2f} ms; Filter GSI {ddb_agg['filter_query']['latency_mean_ms_mean']:.2f} ms; "
        f"COUNT 26 ms (658 dok) s.d. 12.683 ms (23.518 dok); Update {ddb_agg['partial_update']['latency_mean_ms_mean']:.2f} ms."
    )
    if has_v2 and v2_storage and v2_mem:
        dim8_fs += " Dilengkapi hasil terisolasi 5-blok v2 (batch 25 vs 400, penyimpanan data+indeks, & cgroup memory.peak pada Tabel 8–11)."
        dim8_ddb += " Dilengkapi hasil terisolasi 5-blok v2 (GSI ALL/KEYS_ONLY/tanpa GSI, penyimpanan data+indeks, & cgroup memory.peak pada Tabel 8–11)."

    add_styled_table(
        doc,
        "Tabel 1. Perbandingan Komprehensif Firebase Firestore dan Amazon DynamoDB (8 Dimensi)",
        ["No", "Dimensi", "Firebase Firestore", "Amazon DynamoDB"],
        [
            ["1", "Tujuan & Latar Belakang", "Google Cloud / Firebase (GA 2019); sinkronisasi live queries real-time & offline-first web/mobile (Bell et al., 2026).", "AWS (2012); latensi rata-rata satu digit ms rendah (item 1 KB, server-side) hingga 89,2M req/s (Elhemali et al., 2022)."],
            ["2", "Model Data", "Hierarchical Document Store (Collections → Docs → Subcollections); schema-flexible; VectorValue (≤2.048 dim); maks. 1 MiB/dok.", "Key-Value & Document Hybrid (Tables → Items); wajib PK (+ opsional SK); atribut Biner (B); maks. 400 KB/item."],
            ["3", "Struktur Penyimpanan & Arsitektur", "Spanner/Colossus + live query matcher (Autopilot/Slicer); range tablets leksikografis (rawan hotspot ID monoton); Paxos + TrueTime.", "Stateless Request Routers + B-tree SSD + WAL; consistent hashing PK + Adaptive Capacity / split-for-heat; replikasi Paxos 3-AZ."],
            ["4", "Bahasa Query & API", "gRPC/WebChannel SDK; onSnapshot; auto single-field + composite index; server-side count/sum/avg & KNN vector (cloud); Enterprise Pipelines GA Apr 2026 mendukung JOIN subquery & preview full-text (Chen & Nguyen, 2026).", "REST/HTTPS SDK & PartiQL; GetItem/Query (wajib PK)/Scan; LSI (≤5) & GSI (≤20); native ANN Vector Search GA 5 Agt 2026 via SearchVectors + inline filter (AWS, 2026); tanpa JOIN/agregasi analitik native."],
            ["5", "Konsistensi & Transaksi", "CP (PC/EC); Strong Consistency bawaan lintas wilayah; ACID multi-dokumen (batas 500 operasi telah dihapus sejak 2023; batas payload 10 MiB berlaku); offline cache eventual.", "Tunable Read: PC/EL default eventual (0,5 RCU) atau PC/EC strong (1 RCU); ACID 2PC + timestamp ordering ≤100 item / 4 MB (Idziorek et al., 2023)."],
            ["6", "Skalabilitas & Ketersediaan", "Serverless horizontal; aturan ramp-up 500/50/5; ~1 write/s per dokumen tunggal; SLA 99,99%–99,999%; PITR & TTL.", "Serverless horizontal (On-Demand instan / Provisioned); opsional DAX; SLA 99,99%–99,999%; PITR 35 hari, Streams, TTL gratis."],
            ["7", "Ekosistem & Operasional", "Proprietary GCP; Python SDK, Vertex AI, Genkit, LangChain; biaya per doc read/write/delete + storage data & indeks (Semma et al., 2023).", "Proprietary AWS; boto3, SageMaker, Bedrock, Lambda Streams, LangChain; biaya per RCU (4 KB) / WCU (1 KB) + storage tabel & GSI."],
            ["8", "Performansi (Eksperimen 100k arXiv)", dim8_fs, dim8_ddb],
        ],
        col_widths_cm=[0.8, 3.0, 6.1, 6.1],
        font_size_pt=8.4,
    )

    # =========================================================================
    # BAB 4: DOKUMENTASI EKSPERIMEN PERFORMANSI (DIMENSI 8)
    # =========================================================================
    add_h1(doc, "BAB 4. DOKUMENTASI EKSPERIMEN PERFORMANSI (DIMENSI 8)", page_break_before=True)

    add_h2(doc, "4.1 Spesifikasi Lingkungan dan Kontrol Keadilan")
    add_body(
        doc,
        "Karena baik Firebase Firestore maupun Amazon DynamoDB merupakan layanan cloud proprietary, eksperimen terkontrol dijalankan menggunakan runtime resmi masing-masing vendor pada satu mesin fisik yang sama melalui Docker Compose. Kedua container basis data diberikan kuota sumber daya identik (2,0 vCPU, 3,5 GiB RAM, JVM heap -Xms512m -Xmx2560m), dijalankan dalam mode in-memory yang setara (mengingat Firestore Emulator beroperasi di memori JVM), serta dieksekusi secara sekuensial terisolasi agar tidak terjadi kontensi CPU maupun RAM antar-container."
    )

    add_styled_table(
        doc,
        "Tabel 2. Spesifikasi Perangkat Keras, Perangkat Lunak, dan Batas Container Pengujian",
        ["Komponen", "Spesifikasi Terverifikasi"],
        [
            ["Prosesor (CPU Host)", f"{env['cpu_name'].strip()} ({env['cpu_cores']} Cores / {env['cpu_threads']} Threads, {env['cpu_max_clock_mhz']} MHz base)"],
            ["Memori (RAM Host)", f"{env['ram_total_gb']} GB RAM fisik"],
            ["Sistem Operasi & Kernel", f"{env['os_caption']} (Build {env['os_version']}), WSL2 Kernel {env['wsl_kernel']}"],
            ["Docker Engine & Compose", f"{env['docker_version']} | {env['compose_version']}"],
            ["Container DynamoDB Local", "amazon/dynamodb-local:2.5.3 (-sharedDb -inMemory), cpus=2.0, mem_limit=3584m (3,5 GiB), JVM -Xms512m -Xmx2560m"],
            ["Container Firestore Emulator", "eclipse-temurin:21-jre + firebase-tools@13.29.1, cpus=2.0, mem_limit=3584m (3,5 GiB), JVM -Xms512m -Xmx2560m"],
            ["Benchmark Client Runner", "python:3.11.18-slim (boto3 1.35.99, google-cloud-firestore 2.19.0, fastembed 0.5.1, scipy 1.14.1, pandas 2.2.3)"],
        ],
        col_widths_cm=[5.0, 11.0],
        font_size_pt=9.5,
    )

    add_h2(doc, "4.2 Instalasi dan Konfigurasi Docker Compose")
    add_body(
        doc,
        "Seluruh lingkungan dapat direproduksi ulang melalui berkas docker-compose.yml berikut yang menyamakan alokasi komputasi dan memori kedua basis data."
    )
    add_code_block(doc, "Listing 1. Konfigurasi docker-compose.yml (Kesetaraan CPU 2.0, RAM 3,5 GiB, JVM 2,5 GiB)", (repo_root / "docker-compose.yml").read_text(encoding="utf-8"))

    add_h2(doc, "4.3 Dataset 100.000 Record arXiv CS/AI dan Vektor Embedding")
    add_body(
        doc,
        f"Dataset eksperimen dibentuk secara deterministik (seed={ds['seed']}) lewat scripts/prepare_dataset.py yang men-stream {ds['num_records']:,} publikasi ilmiah nyata lintas 13 subbidang Ilmu Komputer dan AI dari cermin HuggingFace Cornell arXiv ({ds['source_dataset']}, tahun publikasi {ds['year_range'][0]}–{ds['year_range'][1]}). Setiap record diperkaya vektor embedding padat 384 dimensi (float32, 1.536 byte) dari judul dan abstrak menggunakan model {ds['embedding_model']} berbasis ONNX Runtime, menghasilkan data/arxiv_100k.parquet berukuran {ds['parquet_size_mb']} MB (SHA-256: {ds['sha256'][:24]}...)."
    )

    cat_rows = [[cat, f"{cnt:,}", f"{cnt / ds['num_records'] * 100:.2f}%"] for cat, cnt in ds["category_distribution"].items()]
    add_styled_table(
        doc,
        "Tabel 3. Distribusi 13 Kategori AI/CS pada Dataset 100.000 Record arXiv",
        ["Kategori Primer arXiv", "Jumlah Dokumen", "Proporsi"],
        cat_rows,
        col_widths_cm=[6.5, 5.0, 4.5],
        font_size_pt=9.0,
        right_align_cols={1, 2},
    )

    add_styled_table(
        doc,
        "Tabel 4. Pemetaan Skema Dataset arXiv 100.000 Record ke Kedua Basis Data",
        ["Komponen Skema", "Firebase Firestore", "Amazon DynamoDB"],
        [
            ["Wadah Data", "Collection arxiv_papers", "Table arxiv_papers (PAY_PER_REQUEST)"],
            ["Primary Key", "Document ID = paper_id (String)", "Partition Key (PK) = paper_id (String)"],
            ["Indeks Sekunder", "Single-field auto-index bawaan + Composite Index (primary_category ASC, year ASC) pada firestore.indexes.json", "Global Secondary Index GSI_CategoryYear (PK=primary_category, SK='YYYY#id'; v1 ProjectionType=ALL; v2 juga menguji KEYS_ONLY dan tanpa GSI)"],
            ["Penyimpanan Embedding 384-Dim", "Bytes (1.536 byte float32 little-endian)", "Binary Attribute B (1.536 byte float32 little-endian)"],
            ["Atribut Target Update", "version_count (Increment(1)), last_indexed_at (ISO UTC)", "version_count (+1 atomic), last_indexed_at (ISO UTC)"],
        ],
        col_widths_cm=[3.6, 6.2, 6.2],
        font_size_pt=9.0,
    )

    add_h2(doc, "4.4 Langkah Pengujian, Verifikasi, dan Tangkapan Layar")
    add_body(
        doc,
        "Pengujian dimulai dari smoke test konektivitas/CRUD (scripts/smoke_test.py) dan dry-run 1.000 record. Pada iterasi awal (Benchmark v1), kedua basis data diuji 3 pengulangan untuk lima operasi dengan seed=42: (1) bulk_insert 100.000 record (8 worker; batch 400 pada Firestore sesuai pilihan konfigurasi skrip ~1,1 MiB/batch vs. batch 25 pada DynamoDB); (2) read_by_key 5.000 kunci acak dengan konsistensi kuat; (3) filter_query 200 kueri (primary_category == X AND year >= Y, limit 100); (4) aggregation_count 50 kueri hitung kategori; dan (5) partial_update 5.000 kunci acak. Pada v1, seluruh 5.000/5.000 read_by_key menemukan dokumen, 200 kueri filter mengembalikan total 20.000 item (200 × limit 100), dan 50 kueri aggregation_count menjumlahkan angka tepat 484.816 pada kedua DB. Untuk membuktikan kesetaraan ID dokumen secara langsung serta mengisolasi pengaruh ukuran batch, proyeksi GSI, pemanasan JVM, dan urutan blok, kami melengkapi pengujian dengan protokol Benchmark v2 (scripts/run_v2.ps1 & scripts/benchmark_v2.py) yang me-restart container sebelum setiap varian, membalik urutan varian pada blok genap, membandingkan hash SHA-256 daftar ID hasil filter, serta membaca cgroup v2 memory.peak."
    )

    smoke_log = (
        "=== Kelompok 22 Benchmark Environment Smoke Test ===\n"
        "[DynamoDB] Connecting to http://dynamodb-local:8000 ...\n"
        "[DynamoDB] PASS — CRUD verified in 24.24 ms\n"
        "[Firestore] Connecting to firestore-emulator:8080 (project=demo-kel22-benchmark) ...\n"
        "[Firestore] PASS — CRUD verified in 32.41 ms\n"
        "=== ALL CHECKS PASSED ==="
    )
    add_code_block(doc, "Listing 2. Bukti Verifikasi Konektivitas dan CRUD Dasar (Smoke Test)", smoke_log)

    add_figure(doc, ss_dir / "ss1_docker_desktop_containers.png", "Gambar 1. Tangkapan Layar Docker Desktop Menampilkan Lingkungan Container Kelompok 22 Berjalan Aktif (Running 2/2).", width_inches=5.9)
    add_figure(doc, ss_dir / "ss2_powershell_smoke_test.png", "Gambar 2. Tangkapan Layar PowerShell Menampilkan Status Healthy pada docker compose ps dan Keberhasilan Smoke Test CRUD.", width_inches=5.9)
    add_figure(doc, ss_dir / "ss3_firestore_emulator_ui.png", "Gambar 3. Tangkapan Layar Firebase Emulator Suite UI (localhost:4000/firestore) Menampilkan Koleksi arxiv_papers dan Struktur Dokumen.", width_inches=5.9)
    add_figure(doc, ss_dir / "ss4_mendeley_library_24refs.png", "Gambar 4. Tangkapan Layar Mendeley Desktop Menampilkan Pengelolaan Referensi Ilmiah Terverifikasi (APA 7th Edition).", width_inches=5.9)

    add_h2(doc, "4.5 Hasil Eksperimen (Data Mentah, Olahan, Analisis COUNT per Kategori, dan Grafik)")
    add_body(
        doc,
        "Tabel 5 dan Tabel 6 memuat hasil mentah 3 pengulangan Benchmark v1 (results/raw/dynamodb_runs.csv dan firestore_runs.csv), Tabel 7 memuat ringkasan rata-rata ± simpangan baku v1, sedangkan Tabel 8 dan Gambar 9 membedah perilaku COUNT berdasarkan ukuran kategori."
    )

    def build_raw_rows(summary_dict: dict[str, Any]) -> list[list[str]]:
        return [
            [
                f"Run {r['run']}",
                r["operation"],
                f"{r['total_ops']:,}",
                f"{r['total_wall_seconds']:.2f}",
                f"{r['throughput_ops_per_sec']:,.2f}",
                f"{r['latency_mean_ms']:.3f}",
                f"{r['latency_p95_ms']:.3f}",
                f"{r['latency_p99_ms']:.3f}",
            ]
            for r in summary_dict["per_run"]
        ]

    add_styled_table(
        doc,
        "Tabel 5. Hasil Mentah Benchmark v1 — Amazon DynamoDB Local (100.000 Record, 3× Pengulangan)",
        ["Run", "Operasi", "Total Ops", "Wall (s)", "Throughput (ops/s)", "Mean (ms)", "p95 (ms)", "p99 (ms)"],
        build_raw_rows(ddb),
        col_widths_cm=[1.3, 3.1, 1.8, 1.6, 2.4, 1.9, 2.0, 1.9],
        font_size_pt=8.4,
        right_align_cols={2, 3, 4, 5, 6, 7},
    )

    add_styled_table(
        doc,
        "Tabel 6. Hasil Mentah Benchmark v1 — Firebase Firestore Emulator (100.000 Record, 3× Pengulangan)",
        ["Run", "Operasi", "Total Ops", "Wall (s)", "Throughput (ops/s)", "Mean (ms)", "p95 (ms)", "p99 (ms)"],
        build_raw_rows(fs),
        col_widths_cm=[1.3, 3.1, 1.8, 1.6, 2.4, 1.9, 2.0, 1.9],
        font_size_pt=8.4,
        right_align_cols={2, 3, 4, 5, 6, 7},
    )

    op_order = ["bulk_insert", "read_by_key", "filter_query", "aggregation_count", "partial_update"]
    summary_rows = []
    for op in op_order:
        for db_label, agg_map in (("Firebase Firestore", fs_agg), ("Amazon DynamoDB", ddb_agg)):
            r = agg_map[op]
            summary_rows.append([
                op,
                db_label,
                f"{r['total_wall_seconds_mean']:.2f} ± {r['total_wall_seconds_std']:.2f}",
                f"{r['throughput_ops_per_sec_mean']:,.2f} ± {r['throughput_ops_per_sec_std']:,.2f}",
                f"{r['latency_mean_ms_mean']:.2f} ± {r['latency_mean_ms_std']:.2f}",
                f"{r['latency_p95_ms_mean']:.2f}",
                f"{r['latency_p99_ms_mean']:.2f}",
            ])

    add_styled_table(
        doc,
        "Tabel 7. Hasil Olahan Komparatif Benchmark v1 (Rata-Rata ± Simpangan Baku, 3 Pengulangan)",
        ["Operasi", "Basis Data", "Wall Time (s)", "Throughput (ops/s)", "Mean Lat. (ms)", "p95 (ms)", "p99 (ms)"],
        summary_rows,
        col_widths_cm=[2.6, 2.9, 2.3, 2.8, 2.4, 1.5, 1.5],
        font_size_pt=8.5,
        right_align_cols={2, 3, 4, 5, 6},
    )

    add_figure(doc, charts_dir / "fig1_throughput_comparison.png", "Gambar 5. Perbandingan Throughput Benchmark v1 (Skala Logaritmik, Rata-Rata ± SD, 3 Run).", width_inches=6.1)
    add_figure(doc, charts_dir / "fig2_latency_percentiles.png", "Gambar 6. Perbandingan Latensi Mean, p95, dan p99 (ms) Benchmark v1.", width_inches=6.1)
    add_figure(doc, charts_dir / "fig3_bulk_insert_time.png", "Gambar 7. Total Waktu Insert Massal Benchmark v1 untuk 100.000 Record (Konfigurasi Awal: Batch 400 vs. Batch 25 + GSI ALL).", width_inches=4.8)
    add_figure(doc, charts_dir / "fig4_latency_cdf.png", "Gambar 8. Kurva Distribusi Kumulatif (CDF) Latensi Run 3 Benchmark v1.", width_inches=6.1)

    # Section B: COUNT per-category analysis (always included!)
    add_h3(doc, "Analisis Mendalam Operasi Aggregation COUNT menurut Ukuran Kategori")
    add_body(
        doc,
        "Pemecahan 50 kueri COUNT pada Run 3 menurut 13 kategori arXiv (Tabel 8 dan Gambar 9) mengungkap pola yang jauh lebih kaya dibandingkan angka rata-rata global semata. Pada kategori berukuran kecil hingga menengah (658 s.d. 5.432 dokumen), DynamoDB Local (GSI ALL) justru jauh lebih cepat dibandingkan Firestore Emulator (25,7 ms vs. 1.110,1 ms pada cs.NE; 711,6 ms vs. 1.087,9 ms pada cs.CR), memenangkan 24 dari 50 kueri uji. Titik silang performa terjadi di antara 5.432 dokumen (cs.CR) dan 9.381 dokumen (cs.RO), di mana paginasi halaman 1 MB pada GSI berproyeksi ALL mulai mendominasi latensi DynamoDB hingga mencapai 12.683,3 ms pada cs.LG (23.518 dokumen). Sebaliknya, latensi Firestore Emulator nyaris konstan di kisaran 1.071–1.121 ms untuk semua kategori tanpa memandang jumlah dokumen hasil—konsisten dengan perilaku pemindaian linear seluruh koleksi di emulator lokal. Oleh karena itu, selisih rata-rata global 3,2× pada v1 bergantung kuat pada komposisi distribusi kategori dataset kami dan tidak boleh digeneralisasi langsung sebagai kinerja layanan cloud produksi."
    )

    if v1_count_rows:
        cnt_tbl_rows = [
            [r["kategori"], f"{int(r['dokumen']):,}", r["kueri"], f"{float(r['dynamodb_ms']):,.1f}", f"{float(r['firestore_ms']):,.1f}"]
            for r in v1_count_rows
        ]
        add_styled_table(
            doc,
            "Tabel 8. Perbandingan Latensi COUNT per Kategori pada Run 3 v1 (results/v1_count_per_kategori/count_per_kategori_run3.csv)",
            ["Kategori arXiv", "Jumlah Dokumen", "Jml Kueri", "DynamoDB GSI ALL (ms)", "Firestore count() (ms)"],
            cnt_tbl_rows,
            col_widths_cm=[3.0, 3.2, 2.2, 3.8, 3.8],
            font_size_pt=8.5,
            right_align_cols={1, 2, 3, 4},
        )
    add_figure(
        doc,
        v1_cnt_dir / "fig_count_per_kategori_v1.png",
        "Gambar 9. Kurva Latensi COUNT Menurut Jumlah Dokumen Kategori (Run 3 v1): Titik Silang Terjadi Antara 5.432 dan 9.381 Dokumen.",
        width_inches=5.8,
    )

    # Automatic Benchmark v2 Section (when results/v2/summary/ exists!)
    if has_v2:
        add_h3(doc, "Hasil Eksperimen Lanjutan Benchmark v2 (Perbandingan Setara 5 Blok Berpasangan)")
        add_body(
            doc,
            "Untuk memisahkan pengaruh ukuran batch (25 vs. 400), proyeksi GSI (ALL vs. KEYS_ONLY vs. tanpa GSI), pemanasan JVM, dan urutan eksekusi, kami menjalankan protokol Benchmark v2 pada lima blok counterbalanced (total 25 sesi terisolasi × 100.000 record) dengan restart container baru dan fase pemanasan 10.000 record sebelum setiap pengukuran. Seluruh 5 blok lulus pemeriksaan kebenaran 100%: 5.000/5.000 pembacaan kunci ditemukan, seluruh 13 kategori COUNT tepat, serta hash SHA-256 daftar ID dokumen hasil filter_query identik persis antara kedua basis data (Tabel 13). Rasio performa dihitung secara berpasangan antar-blok (rata-rata geometrik dengan interval kepercayaan 95% distribusi Student-t pada log-rasio)."
        )
        v2_op_rows = [
            [
                r["operasi"],
                r["varian"],
                f"{float(r['wall_s']):.2f} ± {float(r['wall_s_sd']):.2f}",
                f"{float(r['ops_s']):,.2f} ± {float(r['ops_s_sd']):,.2f}",
                f"{float(r['mean_ms']):.2f} ± {float(r['mean_ms_sd']):.2f}",
                f"{float(r['p95_ms']):.2f}",
                f"{float(r['p99_ms']):.2f}",
            ]
            for r in v2_ops
        ]
        add_styled_table(
            doc,
            "Tabel 9. Ringkasan Performa Operasi Benchmark v2 Antar-Blok (5 Blok, Rata-Rata ± SD; results/v2/summary/operasi.csv)",
            ["Operasi", "Varian", "Wall (s)", "Throughput (ops/s)", "Mean (ms)", "p95 (ms)", "p99 (ms)"],
            v2_op_rows,
            col_widths_cm=[2.8, 2.2, 2.4, 3.0, 2.6, 1.5, 1.5],
            font_size_pt=8.2,
            right_align_cols={2, 3, 4, 5, 6},
        )
        add_styled_table(
            doc,
            "Tabel 10. Rasio Berpasangan dan Interval Kepercayaan 95% Benchmark v2 (results/v2/summary/rasio.csv)",
            ["Perbandingan", "Rasio Waktu", "Rasio", "CI 95% Bawah", "CI 95% Atas", "Simpulan"],
            [[r["perbandingan"], r["rasio_waktu"], r["rasio"], r["ci95_bawah"], r["ci95_atas"], r["simpulan"]] for r in v2_ratios],
            col_widths_cm=[4.2, 3.2, 1.3, 1.7, 1.7, 3.9],
            font_size_pt=8.0,
            right_align_cols={2, 3, 4},
        )
        add_body(
            doc,
            "Tabel 10 menyingkap empat temuan tajam dari desain faktorial v2: (1) Pada bulk_insert, selisih konfigurasi awal (rasio 1,247; CI 95% [1,160; 1,341] — turun dari 1,44× di v1) terurai tepat secara multiplikatif menjadi efek ukuran batch 25 vs. 400 di Firestore (+9,9%; rasio 1,099), biaya penulisan GSI ALL di DynamoDB (+7,6%; rasio 1,076), serta selisih residual mesin lokal saat batch sama-sama 25 dan tanpa GSI (+5,5%; rasio 1,055; 1,099 × 1,076 × 1,055 = 1,247). (2) Pada read_by_key, setelah pemanasan JVM dan pengimbangan urutan blok, hasil justru berbalik dari v1: Amazon DynamoDB Local (1,38 ± 0,20 ms) terbukti 9,9% lebih cepat dibandingkan Firestore Emulator (1,52 ± 0,19 ms; rasio 0,901; CI 95% [0,839; 0,969]). (3) Pada partial_update, tidak ada perbedaan yang meyakinkan antara DynamoDB (1,78 ± 0,24 ms) dan Firestore (1,55 ± 0,36 ms) karena CI 95% memuat 1 (rasio 1,162; CI 95% [0,865; 1,560]). (4) Pada aggregation_count, DynamoDB tetap lebih cepat di 8 dari 13 kategori (cs.NE 21,7 ms hingga cs.CR 690,5 ms; titik silang antara 5.432 dan 9.381 dokumen) sementara Firestore Emulator datar di 1.093–1.185 ms. Menariknya, tidak ada perbedaan yang meyakinkan antara GSI ALL dan GSI KEYS_ONLY pada emulator lokal (rasio 0,941; CI 95% [0,855; 1,036]); pemeriksaan langsung DescribeTable dan jumlah halaman membuktikan bahwa DynamoDB Local 2.5.3 belum memangkas atribut non-kunci pada proyeksi KEYS_ONLY secara fisik (IndexSizeBytes tetap 285,1 MB = ukuran tabel penuh, dan cs.LG tetap dipaginasi menjadi 64 halaman 1 MB seperti GSI ALL)."
        )
        add_styled_table(
            doc,
            "Tabel 11. Perbandingan Penyimpanan Data + Indeks Hasil Hitung Rumus Resmi (results/v2/summary/penyimpanan.csv)",
            ["Konfigurasi Penyimpanan", "Data (MiB)", "Indeks (MiB)", "Total (MiB)"],
            [[r["konfigurasi"], r["data_MiB"], r["indeks_MiB"], r["total_MiB"]] for r in v2_storage],
            col_widths_cm=[7.6, 2.8, 2.8, 2.8],
            font_size_pt=8.8,
            right_align_cols={1, 2, 3},
        )
        add_body(
            doc,
            "Tabel 11 dan Gambar 12 membalikkan kesimpulan penyimpanan v1 yang sebelumnya tidak menghitung indeks otomatis Firestore. Berdasarkan rumus resmi Google Cloud Firestore, pengindeksan single-field otomatis bawaan menambah 755,0 MiB indeks (2,71× ukuran data 279,0 MiB) sehingga totalnya mencapai 1.034,0 MiB—hampir dua kali lipat DynamoDB GSI ALL (562,8 MiB). Mengecualikan tiga field berukuran besar (embedding_f32, abstract, title) dari indeks otomatis Firestore memangkas total penyimpanan sebesar 52,0% menjadi 496,6 MiB. Di sisi DynamoDB, pemakaian proyeksi GSI KEYS_ONLY di layanan cloud produksi hanya memerlukan 15,9 MiB indeks (hemat 94,3% ruang indeks) dengan total paling efisien sebesar 297,3 MiB—lebih hemat 47,2% dibanding GSI ALL dan 71,2% dibanding konfigurasi bawaan Firestore."
        )
        add_styled_table(
            doc,
            "Tabel 12. Memori Puncak Container Sebenarnya via cgroup v2 memory.peak (results/v2/summary/memori_puncak.csv)",
            ["Varian", "Jumlah Blok", "Peak Memory (GiB)", "SD (GiB)"],
            [[r["varian"], r["blok"], r["peak_GiB"], r["sd"]] for r in v2_mem],
            col_widths_cm=[5.2, 3.0, 4.0, 3.8],
            font_size_pt=8.8,
            right_align_cols={1, 2, 3},
        )
        add_body(
            doc,
            "Pembacaan langsung cgroup v2 memory.peak pada Tabel 12 mencatat memori puncak sebesar 2,695 ± 0,172 GiB untuk ddb_all dan 2,638 ± 0,162 GiB untuk ddb_keys (hampir identik karena DynamoDB Local tetap menyimpan salinan penuh pada indeks SQLite), jauh di atas fs_400 sebesar 1,562 ± 0,161 GiB (turun dari snapshot v1 2,48 GiB karena container kini dimulai bersih di tiap blok). Varian ddb_nogsi (0,986 ± 0,006 GiB) dan fs_25 (1,234 ± 0,069 GiB) hanya mengeksekusi bulk_insert sehingga tidak dibandingkan langsung sebagai beban lima operasi penuh; perbedaan RAM puncak tetap mencerminkan kombinasi struktur penyimpanan indeks dan dinamika alokasi heap JVM."
        )
        if v2_chk:
            add_styled_table(
                doc,
                "Tabel 13. Verifikasi Kebenaran Identitas Dokumen Filter & COUNT pada Benchmark v2 (pemeriksaan.csv)",
                ["Blok", "ID Filter Identik (SHA-256)", "COUNT Benar DDB", "COUNT Benar FS", "Read DDB", "Read FS"],
                [[r["blok"], r["id_filter_identik"], r["count_benar_ddb"], r["count_benar_fs"], r["read_ddb"], r["read_fs"]] for r in v2_chk],
                col_widths_cm=[1.5, 4.1, 2.6, 2.6, 2.6, 2.6],
                font_size_pt=8.5,
                right_align_cols={4, 5},
            )
        add_figure(doc, v2_sum_dir / "fig_v2_bulk_insert.png", "Gambar 10. Waktu Bulk Insert Benchmark v2 Menurut Konfigurasi Batch dan GSI (Rata-Rata ± SD 5 Blok).", width_inches=5.8)
        add_figure(doc, v2_sum_dir / "fig_v2_count_per_kategori.png", "Gambar 11. Latensi COUNT per Kategori Benchmark v2 (GSI ALL, GSI KEYS_ONLY, dan Firestore count() — 5 Blok).", width_inches=5.8)
        add_figure(doc, v2_sum_dir / "fig_v2_penyimpanan.png", "Gambar 12. Perbandingan Penyimpanan Data + Indeks Hasil Hitung Rumus Resmi (Konfigurasi Bawaan dan Teroptimasi).", width_inches=5.8)
    else:
        add_body(
            doc,
            "Catatan Metodologis Penyimpanan dan Memori (v1 menuju v2): Data Benchmark v2 belum tersedia saat pembangunan dokumen."
        )

    add_h2(doc, "4.6 Analisis Kritis: Perbandingan Eksperimen Lokal vs. Literatur Cloud")
    add_body(
        doc,
        "Membandingkan hasil benchmark emulator lokal (v1 & v2) dengan literatur sistem produksi cloud (Kim et al., 2023) menyingkap empat perbedaan mekanisme yang krusial:"
    )
    add_bullet(
        doc,
        "Hasil faktorial v2 membuktikan bahwa keunggulan bulk_insert Firestore Emulator (20,32 s vs. 25,29 s; rasio 1,247) terbagi atas ukuran batch 400 vs. 25 (+9,9%), biaya GSI ALL (+7,6%), dan selisih mesin lokal (+5,5%). Di cloud produksi, DynamoDB On-Demand dapat menyebar penulisan lintas banyak partisi secara instan (Elhemali et al., 2022), sedangkan Firestore memerlukan peningkatan trafik bertahap sesuai aturan 500/50/5 (Bell et al., 2026).",
        bold_prefix="1. Insert Massal dan Efek Konfigurasi Batch/GSI: ",
    )
    add_bullet(
        doc,
        "Pada v2, setelah efek pemanasan JVM dan urutan dihilangkan, DynamoDB Local justru lebih cepat 9,9% pada read_by_key (1,38 vs. 1,52 ms; CI 95% [0,839; 0,969]) dan tidak ada perbedaan yang meyakinkan pada partial_update (1,78 vs. 1,55 ms; CI 95% [0,865; 1,560])—sehingga dugaan awal bahwa protokol gRPC selalu mengungguli JSON/HTTP di lokal tidak terbukti secara konsisten. Di lingkungan produksi cloud, Elhemali et al. (2022) melaporkan latensi rata-rata satu digit milidetik rendah untuk item 1 KB diukur di sisi layanan DynamoDB, sedangkan Kot dan Smołka (2023) mencatat latensi operasi satu record Cloud Firestore dari perangkat seluler sebesar 92–122 ms (baca), 77–128 ms (update), dan 95–181 ms (create) yang terutama dipicu overhead jaringan serta jarak geografis ke server cloud. Sementara itu, studi YCSB Ferreira et al. (2025) pada Cassandra, MongoDB, dan Redis menunjukkan secara umum bahwa peningkatan konsistensi ke strong memang membawa penalti performa pada basis data NoSQL terdistribusi.",
        bold_prefix="2. Read by Key dan Update (Lokal vs. Pengukuran Cloud di Literatur): ",
    )
    add_bullet(
        doc,
        "DynamoDB Local unggul 77,9× pada filter_query v2 (15,01 ms vs. 1.168,95 ms; rasio 0,013; dengan hash SHA-256 ID dokumen 100% identik di 5 blok) karena mesin SQLite lokal membangun indeks B-tree nyata bagi GSI_CategoryYear (O(log N + k)), sedangkan Firestore Emulator lokal tampak memindai seluruh 100.000 dokumen secara linear (O(N)). Hasil ini tidak boleh ditafsirkan sebagai keunggulan DynamoDB di cloud karena Cloud Firestore produksi mematerialisasi composite index di atas Spanner sehingga latensi bergantung pada ukuran result set (Bell et al., 2026).",
        bold_prefix="3. Kesenjangan Materialisasi Indeks pada Filter Query: ",
    )
    add_bullet(
        doc,
        "Pada v2 lintas 13 kategori, DynamoDB GSI ALL lebih cepat pada 8/13 kategori (≤5.432 dokumen), sedangkan Firestore lebih cepat pada 5 kategori besar (≥9.381 dokumen) akibat batas evaluasi 1 MB per halaman paginasi DynamoDB (64 halaman untuk cs.LG). Meskipun di DynamoDB Local 2.5.3 varian GSI KEYS_ONLY belum memangkas ukuran indeks SQLite maupun jumlah halaman paginasi (tetap 64 halaman dan 285,1 MB), di AWS cloud produksi proyeksi KEYS_ONLY memangkas indeks 94,3% (15,9 MiB vs. 281,4 MiB) dan dapat dipadukan dengan counter DynamoDB Streams; sementara di Cloud Firestore fungsi agregasi sisi server count() (dokumentasi resmi Cloud Firestore) maupun strategi dokumen ringkasan via Cloud Functions (Semma et al., 2023) sama-sama menekan biaya pembacaan.",
        bold_prefix="4. Ketergantungan Ukuran Kategori pada Aggregation COUNT & Perilaku KEYS_ONLY Emulator: ",
    )

    # =========================================================================
    # SUBBAB 4.7: KETERBATASAN EKSPERIMEN (SECTION D — WAJIB 7 POIN!)
    # =========================================================================
    add_h2(doc, "4.7 Keterbatasan Eksperimen")
    add_body(doc, "Untuk menjaga validitas ilmiah, tujuh keterbatasan eksperimen berikut perlu diperhatikan saat menginterpretasikan hasil:")
    add_bullet(doc, "Emulator lokal berjalan pada satu proses JVM di satu mesin sehingga tidak merepresentasikan replikasi Paxos lintas zona, latensi jaringan antarzona/WAN, maupun mekanisme pemecahan partisi otomatis di cloud produksi.", bold_prefix="1. Emulator bukan layanan cloud: ")
    add_bullet(doc, "Firestore Emulator lokal tampak memindai seluruh koleksi pada kueri filter dan count(), berbeda dari DynamoDB Local yang membangun B-tree SQLite untuk GSI; oleh karena itu rasio ~76× pada filter query tidak mencerminkan perbandingan produksi cloud.", bold_prefix="2. Indeks lokal tidak setara: ")
    add_bullet(doc, "Pada v1, container tidak dinyalakan ulang antar-pengulangan sehingga terlihat tren kenaikan throughput khas pemanasan JVM pada Firestore (bulk insert: 4.529 → 4.732 → 4.886 ops/s; read: 549 → 614 → 725 ops/s). Protokol v2 mengatasi hal ini dengan me-restart container baru dan menjalankan fase warmup sebelum setiap pengukuran.", bold_prefix="3. Pengulangan v1 belum sepenuhnya independen: ")
    add_bullet(doc, "Pada v1, urutan pengujian selalu menempatkan DynamoDB lebih dulu daripada Firestore. Protokol v2 membalik urutan eksekusi varian pada setiap blok genap agar efek urutan saling meniadakan.", bold_prefix="4. Urutan eksekusi tetap pada v1: ")
    add_bullet(doc, "Operasi read_by_key, filter_query, aggregation_count, dan partial_update dijalankan secara sekuensial dari satu klien di satu host, sehingga angka throughput yang tercatat mencerminkan latensi satu utas, bukan kapasitas konkurensi maksimum server.", bold_prefix="5. Satu klien pada satu mesin: ")
    add_bullet(doc, "Angka penyimpanan yang dibandingkan (termasuk perhitungan data + indeks pada v2) merupakan hasil hitung dari rumus dokumentasi resmi AWS dan Google Cloud, bukan catatan tagihan penyimpanan riil pada akun cloud berbayar.", bold_prefix="6. Ukuran penyimpanan adalah hasil hitung: ")
    add_bullet(doc, "Meskipun korpus eksperimen menyimpan 100.000 vektor embedding 384 dimensi (all-MiniLM-L6-v2), operasi pencarian kemiripan vektor (SearchVectors pada DynamoDB maupun findNearest pada Cloud Firestore) tidak dapat diuji secara empiris karena belum didukung pada runtime emulator lokal.", bold_prefix="7. Vector similarity search tidak diuji secara lokal: ")

    # =========================================================================
    # BAB 5: ANALISIS KEBUTUHAN AI DAN STUDI KASUS
    # =========================================================================
    add_h1(doc, "BAB 5. ANALISIS KEBUTUHAN SISTEM AI DAN STUDI KASUS", page_break_before=True)

    add_h2(doc, "5.1 Pemetaan terhadap Lima Kebutuhan Pipeline AI")
    add_body(
        doc,
        "Dengan memadukan profil arsitektur termutakhir 2026, 24 kajian literatur MLOps/RAG/Agent Memory, dan temuan empiris 100.000 record, kedua basis data dipetakan terhadap lima tahapan utama pipeline AI:"
    )

    add_bullet(
        doc,
        "Firestore nyaman untuk menyimpan katalog metadata semi-terstruktur dan anotasi yang skemanya berkembang cepat berkat batas dokumen 1 MiB (2,5× DynamoDB), array bersarang fleksibel, serta agregasi sisi server (count/sum/avg). Namun, entri single-field index otomatis bawaan Firestore dapat memperbesar ukuran penyimpanan apabila field panjang seperti abstrak atau blob embedding tidak dikecualikan dari indeks. Untuk penyerapan metadata berkecepatan tinggi dengan berkas mentah besar, Amazon DynamoDB + Amazon S3 tetap lebih terstruktur (Kreuzberger et al., 2023).",
        bold_prefix="1. Penyimpanan Data Latih dan Metadata: ",
    )
    add_bullet(
        doc,
        "Per Desember 2026, kedua layanan kini sama-sama menyediakan pencarian vektor native di cloud. Cloud Firestore mendukung tipe VectorValue (≤2.048 dimensi) dan kueri findNearest() dengan pre-filtering metadata terindeks. Sementara itu, sejak 5 Agustus 2026 Amazon DynamoDB merilis native vector search (GA) melalui Vector Indexes dan operasi SearchVectors berbasis ANN dengan inline filters (rentang numerik, IN, attribute_exists, operator logika) yang menyatukan data operasional dan pencarian semantik secara serverless (Amazon Web Services, 2026). Kendati demikian, sebagaimana diuraikan Pan, Wang, dan Li (2024), Huang dan Huang (2026), Wu et al. (2026), serta Nandi et al. (2026), dedicated Vector DBMS open-source (seperti Qdrant atau Milvus) tetap relevan ketika sistem membutuhkan portabilitas multi-cloud/on-premise tanpa vendor lock-in, kontrol penuh hyperparameter indeks HNSW (M, efSearch) atau kuantisasi khusus, maupun pencarian hybrid lexical BM25 + dense vector terpadu.",
        bold_prefix="2. Vector Search dan Retrieval-Augmented Generation (RAG): ",
    )
    add_bullet(
        doc,
        "Amazon DynamoDB tetap lebih kuat untuk Online Feature Store dan inference cache karena rancangan router tanpa status yang menargetkan latensi rata-rata satu digit milidetik rendah (item 1 KB server-side; Elhemali et al., 2022), pilihan tunable read consistency, kapasitas On-Demand tanpa ramp-up lambat, serta opsi DAX. Karakteristik ini selaras dengan tuntutan kesegaran fitur dan SLA inferensi ketat (Liu et al., 2023; Wooders et al., 2023). Sebaliknya, aturan ramp-up 500/50/5 dan batas ~1 tulis/detik pada dokumen tunggal membatasi Firestore untuk pembaruan fitur streaming berfrekuensi tinggi.",
        bold_prefix="3. Feature Store dan Inferensi Real-Time: ",
    )
    add_bullet(
        doc,
        "Untuk penelusuran graf multi-hop pada GraphRAG (≥3 hop), keduanya tidak menggantikan basis data graf native dengan index-free adjacency seperti Neo4j atau Amazon Neptune (Peng et al., 2026; Pan et al., 2024). DynamoDB dapat melayani lookup tetangga 1-hop secara efisien lewat pola Adjacency List, sedangkan Firestore Enterprise Edition (Pipelines GA April 2026) baru mempermudah relasi terstruktur via correlated subqueries tetapi belum ditujukan untuk algoritma graf mendalam.",
        bold_prefix="4. Knowledge Graph dan GraphRAG: ",
    )
    add_bullet(
        doc,
        "Pada arsitektur memori agen LLM berlapis (Zhang et al., 2025), kedua basis data saling melengkapi: Firestore unggul pada lapisan interaksi kolaboratif pengguna–agen lewat onSnapshot dan cache offline (Bell et al., 2026), sedangkan DynamoDB unggul pada short-term session state, checkpoint eksekusi multi-agent (PK=session_id, SK=timestamp#step), serta logging telemetri bervolume tinggi dengan penghapusan TTL gratis dan integrasi DynamoDB Streams.",
        bold_prefix="5. Logging, Monitoring, dan Memori Agen AI: ",
    )

    add_styled_table(
        doc,
        "Tabel 14. Matriks Kesesuaian Firebase Firestore vs. Amazon DynamoDB pada Pipeline AI (Diperbarui Des 2026)",
        ["Kebutuhan Pipeline AI", "Firebase Firestore", "Amazon DynamoDB", "Rekomendasi Utama"],
        [
            ["Data Latih & Metadata", "Tinggi (4/5)", "Menengah–Tinggi (3,5/5)", "Firestore (katalog fleksibel & count(); kecualikan indeks field besar); DynamoDB + S3 (high-velocity)"],
            ["Vector Search & RAG", "Tinggi (4/5 — findNearest)", "Tinggi (4/5 — SearchVectors GA Agt 2026)", "Keduanya layak untuk RAG serverless terpadu di masing-masing cloud; Qdrant/Milvus bila butuh multi-cloud, tuning HNSW mendalam, atau hybrid BM25"],
            ["Feature Store & Inferensi", "Terbatas (2/5)", "Sangat Tinggi (5/5)", "Amazon DynamoDB (+ DAX jika butuh sub-milidetik)"],
            ["Knowledge Graph / GraphRAG", "Rendah–Menengah (1,5/5)", "1-Hop Saja (2/5)", "Native Graph DB (Neo4j/Neptune) untuk multi-hop GraphRAG"],
            ["Logging & Memori Agen", "Tinggi — Live UI (4/5)", "Sangat Tinggi — State/TTL (5/5)", "Hybrid: Firestore (live chat/kolaborasi) + DynamoDB (checkpoints, TTL, telemetry Streams)"],
        ],
        col_widths_cm=[3.4, 3.0, 3.3, 6.3],
        font_size_pt=8.6,
    )

    add_h2(doc, "5.2 Studi Kasus Bonus: Real-Time Collaborative AI Research Copilot")
    add_body(
        doc,
        "Menghubungkan korpus eksperimen 100.000 paper arXiv kami, dirancang arsitektur polyglot persistence bagi Real-Time Collaborative AI Research Copilot—asisten riset Multi-Agent RAG bagi peneliti dan mahasiswa untuk pencarian literatur semantik, anotasi kolaboratif waktu nyata, rekomendasi paper personal, serta eksplorasi jejaring sitasi."
    )
    add_figure(
        doc,
        charts_dir / "fig5_hybrid_ai_architecture.png",
        "Gambar 13. Arsitektur Polyglot Persistence yang Direkomendasikan untuk Studi Kasus Real-Time Collaborative AI Research Copilot.",
        width_inches=6.1,
    )
    add_body(
        doc,
        "Pada arsitektur Gambar 13: (1) Firebase Firestore mengelola ruang kerja kolaboratif, sinkronisasi respons agen via onSnapshot, dukungan baca/anotasi offline, serta katalog catatan tim; (2) Amazon DynamoDB menangani Online Feature Store preferensi peneliti, semantic inference cache, checkpoint agen ber-TTL 24 jam, dan log telemetri LLM ber-TTL 30 hari menuju pipeline monitoring via Streams—serta berpotensi melayani native ANN retrieval melalui SearchVectors (GA Agustus 2026) apabila seluruh sistem dikonsolidasikan di ekosistem AWS; dan (3) komponen spesialis melengkapi kebutuhan lanjutan: Qdrant/Milvus apabila sistem menuntut portabilitas lintas-cloud, tuning HNSW kustom, dan hybrid lexical-dense retrieval; Neo4j untuk penelusuran graf sitasi multi-hop GraphRAG (Peng et al., 2026); serta S3/GCS untuk menyimpan berkas PDF penuh melebihi batas 400 KB/1 MiB."
    )

    # =========================================================================
    # BAB 6: KESIMPULAN DAN KENDALA YANG DIHADAPI
    # =========================================================================
    add_h1(doc, "BAB 6. KESIMPULAN DAN KENDALA YANG DIHADAPI", page_break_before=True)

    add_h2(doc, "6.1 Kesimpulan")
    add_body(
        doc,
        "Sintesis terhadap 26 referensi terverifikasi (22 jurnal peer-reviewed 2021–2026, 2 paper USENIX ATC, dan 2 rilis cloud resmi 2026) serta eksperimen empiris terkontrol v1 dan v2 (5 blok counterbalanced × 5 varian × 100.000 publikasi arXiv + 384-dim embedding) menegaskan bahwa Firebase Firestore dan Amazon DynamoDB adalah layanan serverless komplementer bagi lapisan berbeda dalam sistem AI. Eksperimen faktorial v2 menunjukkan: (1) keunggulan bulk_insert Firestore batch 400 (20,32 s vs. 25,29 s; rasio 1,247) terbagi atas ukuran batch (+9,9%), biaya GSI ALL (+7,6%), dan selisih mesin lokal (+5,5%); (2) pada read_by_key berpasangan, DynamoDB Local 9,9% lebih cepat (1,38 vs. 1,52 ms; CI 95% [0,839; 0,969]), sedangkan pada partial_update tidak ada perbedaan yang meyakinkan (CI 95% memuat 1); (3) pada filter_query, DynamoDB Local unggul 77,9× dengan ID dokumen 100% identik (SHA-256) berkat B-tree SQLite vs. scan linear emulator Firestore; (4) pada COUNT lintas 13 kategori, DynamoDB unggul di 8 kategori (≤5.432 dokumen) dengan titik silang antara 5.432–9.381 dokumen sementara Firestore Emulator datar ~1,1 s (dan DynamoDB Local 2.5.3 belum memangkas fisik GSI KEYS_ONLY); serta (5) secara perhitungan rumus resmi data + indeks, indeks otomatis bawaan Firestore membengkak hingga 1.034,0 MiB (755,0 MiB indeks) dan turun 52,0% menjadi 496,6 MiB bila 3 field besar dikecualikan, sedangkan DynamoDB GSI KEYS_ONLY paling hemat di 297,3 MiB (vs. 562,8 MiB GSI ALL). Dengan hadirnya Firestore Enterprise Pipelines (JOIN subquery) dan DynamoDB SearchVectors (GA Agustus 2026), Firestore paling tepat untuk kolaborasi waktu nyata dan offline-first di sisi klien, sementara DynamoDB paling kuat untuk online feature store, memori sesi ber-TTL, dan telemetri MLOps berkecepatan tinggi."
    )

    add_h2(doc, "6.2 Kendala Teknis yang Dihadapi dan Solusi")
    add_bullet(doc, "Volume SQLite amazon/dynamodb-local awalnya gagal ditulis karena kepemilikan root; diatasi dengan penyesuaian izin container dan penyelarasan mode -inMemory agar setara Firestore Emulator.", bold_prefix="1. Izin Volume SQLite & Paritas In-Memory: ")
    add_bullet(doc, "Generasi 100.000 embedding all-MiniLM-L6-v2 dengan 16 thread ONNX bersamaan dengan container DB aktif sempat memicu restart WSL2; diatasi melalui pipeline chunked resumable per 10.000 record (threads=4, batch_size=64) hingga tuntas dalam 23,6 menit.", bold_prefix="2. Beban Memori WSL2 saat Embedding 100k Record: ")
    add_bullet(doc, "Saat eksekusi awal Benchmark v2 (100k record), penyimpanan serentak tiga objek besar Python (DataFrame, list dict, dan payload terserialisasi) di benchmark-runner bersamaan dengan container DB memicu batas RAM VM WSL2 (7,67 GiB); diatasi melalui transformasi in-place serta pembebasan memori eksplisit (del + gc.collect()) sebelum fase kueri tanpa mengubah algoritma sedikit pun, sehingga seluruh 25 sesi varian tuntas 100%.", bold_prefix="3. Optimasi Jejak Memori Runner pada Benchmark v2 (5 Blok): ")
    add_bullet(doc, "Ketiadaan composite index terdistribusi di Firestore Emulator, tidak terpangkasnya atribut non-kunci pada proyeksi KEYS_ONLY di DynamoDB Local 2.5.3, serta ketiadaan vector search lokal (SearchVectors/findNearest) dilaporkan transparan pada Subbab 4.6–4.7 agar tidak menimbulkan klaim berlebihan.", bold_prefix="4. Batasan Fitur Emulator Lokal vs. Layanan Cloud: ")

    # =========================================================================
    # BAB 7: KONTRIBUSI ANGGOTA & PERNYATAAN PENGGUNAAN AI GENERATIF
    # =========================================================================
    add_h1(doc, "BAB 7. KONTRIBUSI ANGGOTA DAN PERNYATAAN PENGGUNAAN AI GENERATIF", page_break_before=False)

    add_h2(doc, "7.1 Kontribusi Setiap Anggota")
    add_styled_table(
        doc,
        "Tabel 15. Rincian Kontribusi Anggota Kelompok 22",
        ["Nama & NIM", "Fokus Utama & Rincian Kontribusi"],
        [
            [
                "Immanuel Alexander Tambunan\n(12S24034)",
                "Penanggung jawab utama Amazon DynamoDB (profil Dimensi 1–7, pemetaan skema PK/GSI, implementasi & eksekusi benchmark DynamoDB v1 & v2); orkestrasi Docker Compose, pembangunan dataset 100k arXiv + embedding, pengolahan statistik & grafik, manajemen GitHub, serta penulisan bersama Laporan, Paper JICSA, dan Presentasi.",
            ],
            [
                "Choqy Pananda Sirait\n(12S24012)",
                "Penanggung jawab utama Firebase Firestore (profil Dimensi 1–7, pembaruan fakta 2026 Pipelines/write-limit, peninjauan hasil Firestore v2); kurasi & perbaikan daftar referensi APA 7th Edition (termasuk perbaikan 5 penulis Semma et al., 2023) di Mendeley, penyusunan analisis kebutuhan AI, serta penulisan dan peninjauan bersama Laporan dan Paper JICSA.",
            ],
        ],
        col_widths_cm=[4.8, 11.2],
        font_size_pt=9.5,
    )

    add_h2(doc, "7.2 Pernyataan Penggunaan AI Generatif")
    add_body(
        doc,
        "Sesuai ketentuan integritas akademik mata kuliah 12S3102 Basis Data Lanjut, Kelompok 22 menyatakan secara transparan penggunaan alat AI generatif selama pengerjaan proyek ini:"
    )
    add_bullet(doc, "Kami menggunakan dua asisten AI generatif: (1) Antigravity (model Gemini) untuk membantu pendalaman konsep arsitektur terdistribusi, penulisan dan debugging skrip eksperimen v1/Docker serta skrip pembangun dokumen, dan penyusunan draf awal teks/bahasa; serta (2) Claude untuk melakukan pemeriksaan kritis terhadap akurasi fakta dan sitasi, penyusunan lembar koreksi, serta perancangan skrip protokol eksperimen Benchmark v2 (benchmark_v2.py, analyze_v2.py, run_v2.ps1).", bold_prefix="Alat AI dan Bagian yang Dibantu: ")
    add_bullet(doc, "Seluruh referensi ilmiah dan catatan rilis 2026 diverifikasi langsung terhadap DOI/URL sumber aslinya (termasuk perbaikan jumlah penulis Semma et al., 2023, ruang lingkup Ferreira et al., 2025, rentang metrik Kot & Smołka, 2023, serta rilis DynamoDB SearchVectors dan Firestore Pipelines 2026) lalu dikelola di Mendeley. Seluruh data eksperimen v1 dan v2 dihasilkan sepenuhnya dari eksekusi nyata pada perangkat keras kami tanpa rekayasa data. Kedua anggota menelaah, menyunting ulang dengan bahasa sendiri, dan bertanggung jawab penuh atas seluruh isi Laporan, Paper JICSA, dan repositori GitHub.", bold_prefix="Pemeriksaan dan Verifikasi oleh Tim: ")

    # =========================================================================
    # DAFTAR PUSTAKA (APA 7TH — 26 REFERENSI TERVERIFIKASI: 22 JURNAL = 84.6%)
    # =========================================================================
    add_h1(doc, "DAFTAR PUSTAKA", page_break_before=True)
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
        add_apa_reference(doc, ref)

    # =========================================================================
    # LAMPIRAN A
    # =========================================================================
    add_h1(doc, "LAMPIRAN A. TAUTAN REPOSITORI GITHUB DAN ARTEFAK REPRODUKTIBILITAS")
    add_body(doc, "Tautan Repositori Resmi: https://github.com/ImmanuelTambunan/nosql-ai-kel22-benchmark-firestore-dynamodb")
    add_styled_table(
        doc,
        "Tabel 16. Inventaris Berkas Reproduktibilitas pada Repositori GitHub Kelompok 22",
        ["Berkas / Direktori", "Fungsi Utama"],
        [
            ["docker-compose.yml & docker/", "Definisi container Amazon DynamoDB Local 2.5.3, Firebase Firestore Emulator 13.29.1, dan Python 3.11 Runner dengan batas sumber daya identik."],
            ["scripts/prepare_dataset.py", "Streaming 100.000 paper arXiv CS/AI + generasi 384-dim all-MiniLM-L6-v2 embeddings secara resumable (seed=42)."],
            ["scripts/benchmark_dynamodb.py & benchmark_firestore.py", "Suite Benchmark v1 (5 operasi × 3 run) beserta benchmark_common.py dan analyze_results.py."],
            ["scripts/run_v2.ps1, benchmark_v2.py, analyze_v2.py", "Protokol Benchmark v2 (5 blok counterbalanced, restart container baru, batch 25/400, GSI ALL/KEYS_ONLY/tanpa GSI, CI 95%, cgroup memory.peak)."],
            ["results/raw/, results/v1_count_per_kategori/, results/v2/", "Data mentah v1, analisis COUNT per kategori v1, serta hasil lengkap dan grafik v2."],
            ["docs/screenshots/", "Empat tangkapan layar terpotong bersih: Docker Desktop, PowerShell smoke test, Firebase Emulator UI, dan Mendeley Desktop."],
            ["references/all_references.ris & .bib", "Referensi ilmiah terverifikasi (APA 7th Edition) siap impor ke Mendeley."],
        ],
        col_widths_cm=[5.4, 10.6],
        font_size_pt=8.8,
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_path))
    print(f"Successfully generated audited Report DOCX: {out_path} (v2_integrated={has_v2})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=str, default="/workspace")
    parser.add_argument("--out", type=str, default="/workspace/results/BDL_Kelompok22_Laporan.docx")
    args = parser.parse_args()
    build_report(Path(args.repo_root), Path(args.out))
