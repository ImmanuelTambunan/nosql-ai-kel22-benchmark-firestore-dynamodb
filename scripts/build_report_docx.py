"""
Builder for Deliverable 1: BDL_Kelompok22_Laporan.docx
======================================================
Generates the complete Indonesian-language Final Benchmark Report for
Kelompok 22 (12S3102 Basis Data Lanjut, Institut Teknologi Del):
  - A4 paper, Times New Roman 12 pt, 1.5 line spacing, APA 7th citations
  - Loads all verified empirical data dynamically from results/raw/*.json
  - Embeds all 6 publication-grade 300 DPI charts from results/charts/*.png
  - Covers all 9 mandatory report sections from W14S01_Tugas_Benchmark_NoSQL_AI.pdf

Usage (inside benchmark-runner container):
  PYTHONPATH=/workspace/data/.pydeps python scripts/build_report_docx.py --out /workspace/results/BDL_Kelompok22_Laporan.docx
"""

from __future__ import annotations

import argparse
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
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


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
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="10" w:space="0" w:color="{NAVY_HEX}"/>'
        f'<w:bottom w:val="single" w:sz="10" w:space="0" w:color="{NAVY_HEX}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def set_repeat_header(row: Any) -> None:
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))


def prevent_row_split(row: Any) -> None:
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def add_page_number_footer(section: Any) -> None:
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r1 = p.add_run("Kelompok 22 — 12S3102 Basis Data Lanjut (Institut Teknologi Del)   |   Halaman ")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(9.5)
    r1.font.color.rgb = MUTED

    fld = parse_xml(r'<w:fldSimple %s w:instr="PAGE"/>' % nsdecls("w"))
    p._p.append(fld)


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
    # subtle bottom border under Chapter heading
    pPr = p._p.get_or_add_pPr()
    pPr.append(
        parse_xml(
            f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="4" w:color="{NAVY_HEX}"/></w:pBdr>'
        )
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

    # Header row
    hdr_row = tbl.rows[0]
    set_repeat_header(hdr_row)
    prevent_row_split(hdr_row)
    for j, h in enumerate(headers):
        cell = hdr_row.cells[j]
        set_cell_shading(cell, NAVY_HEX)
        set_cell_margins(cell, top=80, bottom=80, left=80, right=80)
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
            set_cell_margins(cell, top=60, bottom=60, left=80, right=80)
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


def add_figure(doc: Document, img_path: Path, caption: str, width_inches: float = 6.1) -> None:
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(8)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.keep_with_next = True
    run = p_img.add_run()
    run.add_picture(str(img_path), width=Inches(width_inches))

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
    """Add an APA 7th reference with hanging indent and properly italicized journal/volume."""
    prefix, italic_part, suffix = parts
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.left_indent = Cm(1.27)
    p.paragraph_format.first_line_indent = Cm(-1.27)
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.space_after = Pt(5)
    for txt, is_ital in ((prefix, False), (italic_part, True), (suffix, False)):
        if not txt:
            continue
        r = p.add_run(txt)
        r.font.name = "Times New Roman"
        r.font.size = Pt(11)
        r.font.italic = is_ital


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def build_report(repo_root: Path, out_path: Path) -> None:
    raw_dir = repo_root / "results" / "raw"
    charts_dir = repo_root / "results" / "charts"
    ss_dir = repo_root / "docs" / "screenshots"

    ddb = load_json(raw_dir / "dynamodb_summary.json")
    fs = load_json(raw_dir / "firestore_summary.json")
    ds = load_json(raw_dir / "dataset_summary.json")
    env = load_json(raw_dir / "environment_specs.json")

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
    r = p_inst.add_run("INSTITUT TEKNOLOGI DEL\nFAKULTAS INFORMATIKA DAN TEKNIK ELEKTRO (FITE)\nMATA KULIAH 12S3102 — BASIS DATA LANJUT")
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
            ["1", "Immanuel Alexander Tambunan", "12S24034", "nuelimmanuel29@gmail.com", "Amazon DynamoDB (Dimensi 1–7, skrip & pengujian DynamoDB, integrasi Git)"],
            ["2", "Choqy Pananda Sirait", "12S24012", "choqypenandasirait@gmail.com", "Firebase Firestore (Dimensi 1–7, skrip & pengujian Firestore, kurasi Mendeley)"],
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
        "Sistem kecerdasan buatan (AI) modern—mulai dari mesin rekomendasi waktu nyata, Retrieval-Augmented Generation (RAG), hingga agen otonom berbasis Large Language Model (LLM)—tidak lagi hanya mengandalkan tabel relasional statis. Di dalam satu pipeline AI, data mengalir dalam bentuk yang sangat beragam: dokumen teks semi-terstruktur dengan atribut yang berubah-ubah, vektor embedding berdimensi tinggi, vektor fitur untuk inferensi berlatensi rendah, relasi entitas graf, hingga rekam jejak memori percakapan agen (Kreuzberger et al., 2023; Pan, Wang, & Li, 2024; Zhang et al., 2025). Basis data relasional konvensional tetap unggul pada integritas referensial dan join multi-tabel, tetapi sering terhambat ketika harus menyerap trafik tak menentu (bursty), menskalakan penyimpanan horizontal tanpa waktu henti, atau melayani pembacaan berbasis kunci dalam hitungan milidetik (Khan et al., 2023; Dong et al., 2024)."
    )
    add_body(
        doc,
        "Di antara beragam sistem basis data NoSQL modern, paradigma cloud-native serverless semakin mendominasi karena memisahkan lapisan komputasi dan penyimpanan sehingga pengembang terbebas dari konfigurasi klaster manual maupun kapasitas menganggur (Li et al., 2022; Mullapudi, 2025). Kelompok 22 memilih dua layanan NoSQL serverless unggulan yang merepresentasikan dua kategori serta filosofi arsitektur berbeda: Firebase Firestore (kategori Document Store dari Google Cloud) dan Amazon DynamoDB (kategori Key-Value & Document Hybrid dari Amazon Web Services). Keduanya sering dipertimbangkan secara bersamaan oleh tim rekayasa AI, namun menyembunyikan trade-off arsitektural yang kontras antara sinkronisasi klien real-time berkonsistensi kuat (Bell et al., 2026) dan latensi single-digit millisecond berbasis partition key dengan konsistensi yang dapat diatur (Elhemali et al., 2022)."
    )

    add_h2(doc, "1.2 Rumusan Tujuan dan Ruang Lingkup")
    add_body(doc, "Sesuai pedoman tugas proyek akhir mata kuliah 12S3102 Basis Data Lanjut, laporan ini disusun untuk mencapai empat tujuan utama:")
    add_bullet(doc, "Menganalisis secara seimbang profil teknis Firebase Firestore dan Amazon DynamoDB pada tujuh dimensi kajian literatur (tujuan, model data, arsitektur penyimpanan, bahasa query/API, konsistensi/transaksi, skalabilitas/ketersediaan, dan ekosistem/biaya) berdasarkan 24 referensi ilmiah terverifikasi.")
    add_bullet(doc, "Merancang dan mengeksekusi eksperimen benchmark lokal yang adil dan dapat direproduksi menggunakan Docker Compose terhadap dataset AI nyata sebanyak 100.000 publikasi ilmiah arXiv CS/AI beserta 100.000 vektor embedding 384 dimensi (all-MiniLM-L6-v2) dalam tiga pengulangan independen.")
    add_bullet(doc, "Membandingkan secara kritis hasil empiris emulator lokal terhadap capaian arsitektur produksi cloud pada literatur (Bell et al., 2026; Elhemali et al., 2022; Ferreira et al., 2025; Semma, 2023) guna mengidentifikasi penyebab penyimpangan performa.")
    add_bullet(doc, "Memetakan kecocokan kedua basis data terhadap lima kebutuhan inti pipeline AI serta merumuskan arsitektur polyglot persistence pada studi kasus Real-Time Collaborative AI Research Copilot.")

    # =========================================================================
    # BAB 2: PROFIL LENGKAP BASIS DATA (DIMENSI 1-7)
    # =========================================================================
    add_h1(doc, "BAB 2. PROFIL LENGKAP BASIS DATA (DIMENSI 1–7)", page_break_before=True)

    add_h2(doc, "2.1 Firebase Firestore (Penanggung Jawab: Choqy Pananda Sirait — 12S24012)")

    add_h3(doc, "Dimensi 1 — Tujuan dan Latar Belakang")
    add_body(
        doc,
        "Firebase Firestore (secara resmi Cloud Firestore) adalah layanan basis data dokumen NoSQL fully managed dan serverless yang dikembangkan oleh Google Cloud serta dirilis secara umum (GA) pada tahun 2019. Firestore dirancang sebagai penerus generasi berikutnya bagi Firebase Realtime Database (RTDB) sekaligus Google Cloud Datastore. Jika RTDB menyimpan seluruh data sebagai satu pohon JSON besar yang membatasi kemampuan filter bertingkat dan distribusi multi-wilayah, Firestore dibangun untuk menyediakan kueri terindeks yang kaya, konsistensi kuat lintas wilayah, serta mekanisme live queries dan dukungan offline-first untuk aplikasi web, seluler, maupun backend interaktif (Bell et al., 2026; Kot & Smołka, 2023)."
    )

    add_h3(doc, "Dimensi 2 — Model Data")
    add_body(
        doc,
        "Firestore menggunakan model dokumen hierarkis berpola Collections → Documents → Subcollections. Setiap dokumen berisi pasangan atribut dan nilai menyerupai JSON serta bersifat schema-flexible sehingga dokumen dalam satu koleksi dapat berevolusi tanpa perintah migrasi tabel (Khan et al., 2023). Tipe data bawaannya mencakup String, 64-bit Integer, 64-bit Double, Boolean, Timestamp, GeoPoint, Bytes (biner), Reference, Array, Map bersarang, serta tipe khusus VectorValue hingga 2.048 dimensi pada layanan Cloud Firestore untuk menyimpan embedding AI. Batas maksimum satu dokumen ditetapkan sebesar 1 MiB dengan kedalaman subcollection hingga 100 tingkat."
    )

    add_h3(doc, "Dimensi 3 — Struktur Penyimpanan dan Arsitektur")
    add_body(
        doc,
        "Di lingkungan produksi Google Cloud, Firestore berdiri di atas infrastruktur penyimpanan terdistribusi berskala global (Cloud Spanner dan Colossus) yang dipadukan dengan lapisan mesin pemadanan kueri waktu nyata (live database engine) serta layanan orkestrasi beban otomatis seperti Autopilot dan Slicer (Bell et al., 2026; Dong et al., 2024). Dokumen dan indeks disimpan dalam urutan leksikografis pada partisi rentang (range tablets) berbasis penyimpanan log-structured. Konsekuensinya, penggunaan ID dokumen sekuensial atau monoton (misalnya timestamp) dapat memicu penumpukan trafik pada satu partisi (hotspotting), sehingga ID acak sangat dianjurkan. Replikasi sinkron dilakukan antar-zona/wilayah melalui konsensus Paxos dan TrueTime, menghasilkan jaminan kunci bahwa latensi kueri produksi berbanding lurus dengan ukuran himpunan hasil (result set), bukan ukuran total koleksi."
    )

    add_h3(doc, "Dimensi 4 — Bahasa Query dan API")
    add_body(
        doc,
        "Firestore diakses melalui fluent API pada SDK resmi berbasis gRPC (Python, Node.js, Java, Go) dan WebChannel/REST (Web/Mobile). Kemampuan kuerinya meliputi kesetaraan, filter rentang, keanggotaan himpunan (in, array-contains), pengurutan, paginasi kursor, serta real-time snapshot listeners (onSnapshot) yang mendorong pembaruan dokumen ke klien secara instan (Bell et al., 2026). Setiap field secara bawaan memiliki single-field index otomatis (yang dapat dikecualikan untuk atribut biner besar), sedangkan filter multi-atribut membutuhkan composite index. Firestore mendukung agregasi sisi server (count, sum, avg) tanpa mentransfer isi dokumen ke klien sehingga memangkas biaya baca (Semma, 2023), serta pencarian vektor KNN (findNearest dengan metrik Cosine, Euclidean, Dot Product) di layanan cloud. Keterbatasan utamanya ialah ketiadaan join antar-koleksi native dan ketiadaan mesin pencarian full-text bawaan."
    )

    add_h3(doc, "Dimensi 5 — Konsistensi dan Transaksi")
    add_body(
        doc,
        "Pada taksonomi teorema CAP dan kerangka PACELC, arsitektur produksi Cloud Firestore berada pada kategori CP (PC/EC) karena mengutamakan Strong Consistency (linearizability / external consistency) secara default bahkan lintas wilayah (Ahmed et al., 2023; Bell et al., 2026). Pada aplikasi web dan seluler, SDK menambahkan local persistence cache agar klien tetap dapat membaca dan menulis saat terputus dari jaringan, lalu menyinkronkan perubahan secara eventual begitu koneksi pulih. Firestore juga mendukung transaksi ACID multi-dokumen hingga 500 operasi per transaksi/WriteBatch, menggunakan optimistic concurrency control di SDK klien dan pessimistic locking di SDK server."
    )

    add_h3(doc, "Dimensi 6 — Skalabilitas dan Ketersediaan")
    add_body(
        doc,
        "Firestore menskalakan kapasitas komputasi dan partisi secara horizontal tanpa campur tangan pengguna (Hassan et al., 2021; Mullapudi, 2025). Kendati elastis, layanan ini menerapkan pedoman peningkatan trafik bertahap (aturan 500/50/5: mulai dari 500 ops/detik dan naik maksimum 50% setiap 5 menit) agar mekanisme pemecahan partisi otomatis tidak memicu throttling (Bell et al., 2026). Selain itu, laju pembaruan berkelanjutan pada satu dokumen yang sama dibatasi sekitar 1 penulisan per detik untuk meredam kontensi kunci. SLA ketersediaan mencapai 99,99% (regional) hingga 99,999% (multi-region), didukung Point-in-Time Recovery (PITR) dan kebijakan Time-to-Live (TTL)."
    )

    add_h3(doc, "Dimensi 7 — Ekosistem dan Operasional")
    add_body(
        doc,
        "Firestore merupakan layanan proprietary di Google Cloud Platform (GCP) dengan tingkat ketergantungan vendor (vendor lock-in) tinggi, namun menyediakan Firebase Emulator Suite untuk pengujian lokal. Di ekosistem AI Python, tersedia SDK google-cloud-firestore, integrasi native Vertex AI, Firebase Genkit, serta konektor LangChain (FirestoreVectorStore dan FirestoreChatMessageHistory). Skema penagihan dihitung per jumlah document reads, writes, dan deletes ditambah biaya penyimpanan serta transfer keluar jaringan. Studi Semma (2023) menunjukkan bahwa rancangan skema yang memicu pembacaan dokumen berulang dapat melipatgandakan biaya baca, sehingga agregasi sisi server dan denormalisasi terukur sangat penting."
    )

    add_h2(doc, "2.2 Amazon DynamoDB (Penanggung Jawab: Immanuel Alexander Tambunan — 12S24034)")

    add_h3(doc, "Dimensi 1 — Tujuan dan Latar Belakang")
    add_body(
        doc,
        "Amazon DynamoDB adalah layanan basis data NoSQL serverless berorientasi key-value dan dokumen yang diperkenalkan Amazon Web Services (AWS) pada tahun 2012. Berakar dari pengalaman operasional e-commerce Amazon dan evolusi makalah sistem Dynamo (2007), DynamoDB dirancang untuk satu tujuan rekayasa yang sangat tegas: menghadirkan latensi single-digit millisecond yang stabil dan dapat diprediksi pada skala beban ekstrem tanpa manajemen klaster manual. Pada pengujian operasional Amazon Prime Day, DynamoDB terbukti melayani puncak trafik hingga 89,2 juta permintaan per detik secara mulus (Elhemali et al., 2022)."
    )

    add_h3(doc, "Dimensi 2 — Model Data")
    add_body(
        doc,
        "DynamoDB menyusun data ke dalam hierarki Tables → Items → Attributes. Atribut non-kunci sepenuhnya schema-less, tetapi setiap tabel wajib mendefinisikan Primary Key sejak awal—baik berupa Partition Key (PK) tunggal maupun kunci komposit Partition Key + Sort Key (SK). Rancangan skema DynamoDB sangat dipandu oleh pola akses aplikasi (access-pattern-driven / single-table design). Tipe data mencakup skalar String (S), Number (N), Binary (B—sangat efisien untuk menyimpan vektor embedding float32 mentah tanpa overhead konversi Decimal), himpunan (SS, NS, BS), serta tipe bersarang List (L) dan Map (M). Ukuran maksimum satu item dibatasi ketat pada 400 KB sehingga berkas media atau teks masif biasanya dialihkan ke Amazon S3."
    )

    add_h3(doc, "Dimensi 3 — Struktur Penyimpanan dan Arsitektur")
    add_body(
        doc,
        "Arsitektur DynamoDB menerapkan disagregasi komputasi-penyimpanan yang matang (Dong et al., 2024; Elhemali et al., 2022). Permintaan klien diterima oleh Stateless Request Routers yang mengautentikasi IAM dan meneruskannya ke partisi tujuan melalui cache metadata. Data aktual disimpan pada Storage Nodes menggunakan mesin B-tree di atas SSD lokal berpasangan dengan write-ahead replication log. Tabel dipecah secara horizontal lewat consistent hashing pada Partition Key (dan diurutkan secara leksikografis menurut Sort Key di dalam partisi). Setiap partisi direplikasi secara tiga arah lintas tiga Availability Zones (AZ) menggunakan konsensus Paxos dengan pemilihan leader. Untuk menahan lonjakan hot partition, DynamoDB memadukan Global Admission Control (GAC), Adaptive Capacity, serta mekanisme pemecahan partisi otomatis berbasis beban trafik (split-for-heat) maupun batas ukuran 10 GB."
    )

    add_h3(doc, "Dimensi 4 — Bahasa Query dan API")
    add_body(
        doc,
        "Interaksi dilakukan via protokol REST/JSON over HTTPS menggunakan AWS SDK (seperti boto3 di Python) serta dukungan bahasa kueri kompatibel-SQL bernama PartiQL untuk operasi CRUD terarah. Operasi inti meliputi GetItem, PutItem, UpdateItem (mendukung ekspresi parsial & atomic counters), DeleteItem, BatchGetItem (maks. 100 item), BatchWriteItem (maks. 25 item), Query (wajib mencantumkan kesetaraan PK dengan filter rentang opsional pada SK), dan Scan (pemindaian penuh tabel yang mahal). Indeks sekunder terdiri atas Local Secondary Index (LSI, maks. 5, berbagi PK, mendukung strong consistency) dan Global Secondary Index (GSI, default maks. 20, PK/SK bebas, bersifat eventually consistent). DynamoDB tidak menyediakan join native, tidak memiliki agregasi analitik bawaan (Select='COUNT' tetap memindai halaman 1 MB secara sekuensial), dan tidak memiliki vector similarity search native."
    )

    add_h3(doc, "Dimensi 5 — Konsistensi dan Transaksi")
    add_body(
        doc,
        "Keunggulan utama DynamoDB pada Dimensi 5 adalah tunable read consistency per permintaan (Elhemali et al., 2022; Ferreira et al., 2025). Secara default, pembacaan bersifat Eventually Consistent (kategori PC/EL pada PACELC) dengan biaya hanya 0,5 RCU dan latensi paling rendah karena dapat dilayani oleh replika mana pun. Apabila aplikasi membutuhkan data termutakhir, klien cukup mengaktifkan parameter ConsistentRead=True (kategori PC/EC, biaya 1 RCU) agar kueri diarahkan ke Paxos leader. Untuk integritas multi-entitas, DynamoDB menyediakan transaksi ACID lintas-item maupun lintas-tabel (TransactWriteItems/TransactGetItems hingga 100 item atau 4 MB) menggunakan protokol two-phase commit berbasis timestamp ordering tanpa pengelola kunci global (Idziorek et al., 2023)."
    )

    add_h3(doc, "Dimensi 6 — Skalabilitas dan Ketersediaan")
    add_body(
        doc,
        "DynamoDB menawarkan dua mode penskalaan serverless horizontal: On-Demand (penyesuaian kapasitas instan pay-per-request tanpa warm-up panjang—ideal untuk trafik AI yang fluktuatif) serta Provisioned + Auto Scaling (lebih ekonomis untuk beban stabil). Untuk aplikasi yang menuntut latensi sub-milidetik, tersedia lapisan in-memory cache terkelola DynamoDB Accelerator (DAX). Ketersediaan layanan dijamin SLA 99,99% (tabel regional) dan 99,999% (DynamoDB Global Tables active-active lintas wilayah), lengkap dengan PITR 35 hari, DynamoDB Streams untuk pemrosesan event-driven, dan penghapusan item otomatis gratis lewat Time-to-Live (TTL)."
    )

    add_h3(doc, "Dimensi 7 — Ekosistem dan Operasional")
    add_body(
        doc,
        "DynamoDB merupakan layanan proprietary di ekosistem AWS dengan lock-in tinggi; pengembangan lokal difasilitasi image resmi amazon/dynamodb-local berbasis Java dan SQLite. Di ranah AI Python, integrasinya sangat matang lewat boto3, AWS Lambda (berbasis Streams), Amazon SageMaker (online feature store & metadata), Amazon Bedrock, serta integrasi LangChain/LangGraph untuk penyimpanan sesi percakapan dan checkpoint agen. Biaya dihitung berdasarkan Read/Write Request Units (per blok 4 KB untuk baca dan 1 KB untuk tulis) serta kapasitas penyimpanan (GB/bulan)—sangat efisien untuk pembacaan kunci langsung, namun cepat mahal bila skema memaksa pemindaian penuh atau duplikasi GSI ProjectionType ALL pada item besar."
    )

    # =========================================================================
    # BAB 3: TABEL PERBANDINGAN 8 DIMENSI
    # =========================================================================
    add_h1(doc, "BAB 3. PERBANDINGAN KOMPREHENSIF 8 DIMENSI", page_break_before=True)
    add_body(
        doc,
        "Tabel 1 merangkum perbandingan setara antara Firebase Firestore dan Amazon DynamoDB pada seluruh delapan dimensi benchmark, menggabungkan sintesis kajian literatur (Dimensi 1–7) dengan bukti empiris nyata dari eksperimen 100.000 record arXiv (Dimensi 8)."
    )

    ddb_table_mib = ddb["per_run"][0]["reported_table_size_bytes"] / (1024 * 1024)
    ddb_total_mib = ddb["per_run"][0]["reported_total_storage_bytes"] / (1024 * 1024)
    fs_doc_mib = fs["per_run"][0]["estimated_firestore_doc_storage_bytes"] / (1024 * 1024)

    add_styled_table(
        doc,
        "Tabel 1. Perbandingan Komprehensif Firebase Firestore dan Amazon DynamoDB (8 Dimensi)",
        ["No", "Dimensi", "Firebase Firestore", "Amazon DynamoDB"],
        [
            ["1", "Tujuan & Latar Belakang", "Google Cloud / Firebase (GA 2019); dibangun untuk sinkronisasi klien real-time, live queries, dan offline-first (Bell et al., 2026).", "AWS (2012); evolusi Dynamo (2007) demi latensi single-digit ms yang stabil pada skala puluhan juta req/detik (Elhemali et al., 2022)."],
            ["2", "Model Data", "Hierarchical Document Store (Collections → Documents → Subcollections); schema-flexible; tipe VectorValue (≤2.048 dim); maks. 1 MiB/dokumen.", "Key-Value & Document Hybrid (Tables → Items); wajib PK (+ opsional SK); atribut biner (B) hemat untuk embedding; maks. 400 KB/item."],
            ["3", "Struktur Penyimpanan & Arsitektur", "Google Spanner/Colossus + live query matcher (Autopilot/Slicer); range partitioning leksikografis; replikasi Paxos + TrueTime; rawan hotspotting ID monoton.", "Stateless Request Routers + B-tree SSD Storage Nodes + WAL; consistent hashing PK + Adaptive Capacity / split-for-heat; replikasi Paxos 3-AZ."],
            ["4", "Bahasa Query & API", "SDK gRPC/REST (fluent API); onSnapshot real-time; auto single-field + composite index; native server-side count()/sum()/avg() & KNN vector search (cloud).", "REST/HTTPS SDK (boto3) & PartiQL; GetItem/Query (wajib PK)/Scan; LSI (≤5) & GSI (≤20); tanpa JOIN, agregasi analitik native, maupun vector search native."],
            ["5", "Konsistensi & Transaksi", "CP (PC/EC); Strong Consistency default lintas wilayah; ACID multi-dokumen (≤500 dok); offline cache klien sinkron eventual.", "Tunable Read Consistency: PC/EL default eventual (0,5 RCU) atau PC/EC strong (1 RCU); ACID 2PC + timestamp ordering (≤100 item / 4 MB; Idziorek et al., 2023)."],
            ["6", "Skalabilitas & Ketersediaan", "Serverless horizontal; aturan ramp-up 500/50/5; ~1 write/s per dokumen sama; SLA 99,99%–99,999%; PITR & TTL.", "Serverless horizontal (On-Demand instan / Provisioned); opsional cache DAX mikrodetik; SLA 99,99%–99,999%; PITR 35 hari, Streams, TTL gratis."],
            ["7", "Ekosistem & Operasional", "Proprietary GCP; Python SDK, Vertex AI, Genkit, LangChain; biaya per doc read/write/delete + storage (sensitif fan-out reads; Semma, 2023).", "Proprietary AWS; boto3, SageMaker Feature Store, Bedrock, Lambda Streams, LangChain; biaya per RCU/WCU (4 KB/1 KB) + storage."],
            [
                "8",
                "Performansi (Eksperimen 100k arXiv, 3× Run)",
                f"Bulk 100k: {fs_agg['bulk_insert']['total_wall_seconds_mean']:.2f}±{fs_agg['bulk_insert']['total_wall_seconds_std']:.2f} s ({fs_agg['bulk_insert']['throughput_ops_per_sec_mean']:,.0f} ops/s); Read: {fs_agg['read_by_key']['latency_mean_ms_mean']:.2f} ms (p99 {fs_agg['read_by_key']['latency_p99_ms_mean']:.2f} ms); Filter: {fs_agg['filter_query']['latency_mean_ms_mean']:.1f} ms (scan lokal); Count: {fs_agg['aggregation_count']['latency_mean_ms_mean']:.1f} ms; Update: {fs_agg['partial_update']['latency_mean_ms_mean']:.2f} ms; Storage est.: {fs_doc_mib:.1f} MiB; RAM puncak: 2,48 GiB.",
                f"Bulk 100k: {ddb_agg['bulk_insert']['total_wall_seconds_mean']:.2f}±{ddb_agg['bulk_insert']['total_wall_seconds_std']:.2f} s ({ddb_agg['bulk_insert']['throughput_ops_per_sec_mean']:,.0f} ops/s); Read: {ddb_agg['read_by_key']['latency_mean_ms_mean']:.2f} ms (p99 {ddb_agg['read_by_key']['latency_p99_ms_mean']:.2f} ms); Filter GSI: {ddb_agg['filter_query']['latency_mean_ms_mean']:.2f} ms (p99 {ddb_agg['filter_query']['latency_p99_ms_mean']:.2f} ms); Count GSI: {ddb_agg['aggregation_count']['latency_mean_ms_mean']:.1f} ms; Update: {ddb_agg['partial_update']['latency_mean_ms_mean']:.2f} ms; Storage: {ddb_total_mib:.1f} MiB ({ddb_table_mib:.1f}×2); RAM puncak: 2,83 GiB.",
            ],
        ],
        col_widths_cm=[0.8, 3.0, 6.1, 6.1],
        font_size_pt=8.5,
    )

    # =========================================================================
    # BAB 4: DOKUMENTASI EKSPERIMEN PERFORMANSI (DIMENSI 8)
    # =========================================================================
    add_h1(doc, "BAB 4. DOKUMENTASI EKSPERIMEN PERFORMANSI (DIMENSI 8)", page_break_before=True)

    add_h2(doc, "4.1 Spesifikasi Lingkungan dan Kontrol Keadilan")
    add_body(
        doc,
        "Karena baik Firebase Firestore maupun Amazon DynamoDB merupakan layanan cloud proprietary yang tidak dapat diinstal langsung sebagai klaster open-source mandiri, eksperimen terkontrol dijalankan menggunakan runtime resmi masing-masing vendor di atas satu mesin fisik yang sama melalui orkestrasi Docker Compose. Untuk menjamin paritas arsitektural yang adil, kedua container basis data diberikan batas sumber daya yang 100% identik, dijalankan dalam mode in-memory yang setara (mengingat Firestore Emulator secara intrinsik beroperasi di memori JVM), dan dieksekusi secara sekuensial terisolasi—hanya satu container basis data aktif pada saat diuji—agar tidak terjadi perebutan CPU maupun RAM host."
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
            ["Benchmark Client Runner", "python:3.11.18-slim (boto3 1.35.99, google-cloud-firestore 2.19.0, fastembed 0.5.1, pandas 2.2.3) pada jaringan Docker benchmark-net"],
        ],
        col_widths_cm=[5.0, 11.0],
        font_size_pt=9.5,
    )

    add_h2(doc, "4.2 Instalasi dan Konfigurasi Docker Compose")
    add_body(
        doc,
        "Seluruh lingkungan dapat direplikasi ulang dengan perintah tunggal pada repositori GitHub kami. Cuplikan berkas docker-compose.yml berikut menunjukkan kesetaraan kuota komputasi dan memori yang diterapkan pada kedua layanan."
    )
    compose_snippet = (repo_root / "docker-compose.yml").read_text(encoding="utf-8")
    add_code_block(doc, "Listing 1. Konfigurasi docker-compose.yml (Kesetaraan CPU 2.0, RAM 3,5 GiB, JVM 2,5 GiB)", compose_snippet)

    add_h2(doc, "4.3 Dataset 100.000 Record arXiv CS/AI dan Vektor Embedding")
    add_body(
        doc,
        f"Dataset eksperimen dibangun secara deterministik (seed={ds['seed']}) menggunakan skrip scripts/prepare_dataset.py yang men-stream {ds['num_records']:,} publikasi ilmiah nyata lintas 13 subbidang Ilmu Komputer dan AI dari cermin publik HuggingFace Cornell arXiv ({ds['source_dataset']}, rentang tahun publikasi {ds['year_range'][0]}–{ds['year_range'][1]}). Setiap record diperkaya vektor embedding padat 384 dimensi (float32, 1.536 byte) dari judul dan abstrak menggunakan model standar RAG {ds['embedding_model']} berbasis ONNX Runtime (fastembed). Berkas hasil tersimpan dalam format kolom terkompresi data/arxiv_100k.parquet berukuran {ds['parquet_size_mb']} MB (SHA-256: {ds['sha256'][:24]}...)."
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
        "Tabel 4. Pemetaan Skema Adil Dataset arXiv 100.000 Record ke Kedua Basis Data",
        ["Komponen Skema", "Firebase Firestore", "Amazon DynamoDB"],
        [
            ["Wadah Data", "Collection arxiv_papers", "Table arxiv_papers (BillingMode=PAY_PER_REQUEST)"],
            ["Primary Key", "Document ID = paper_id (String)", "Partition Key (PK) = paper_id (String)"],
            ["Indeks Sekunder", "Single-field auto-index + Composite Index (primary_category ASC, year ASC) pada firestore.indexes.json", "Global Secondary Index GSI_CategoryYear (PK=primary_category, SK=year_paper_id='YYYY#id', ProjectionType=ALL)"],
            ["Penyimpanan Embedding 384-Dim", "Bytes (1.536 byte float32 little-endian)", "Binary Attribute B (1.536 byte float32 little-endian)"],
            ["Atribut Target Update", "version_count (Increment(1)), last_indexed_at (ISO UTC)", "version_count (+1 atomic), last_indexed_at (ISO UTC)"],
        ],
        col_widths_cm=[3.6, 6.2, 6.2],
        font_size_pt=9.0,
    )

    add_h2(doc, "4.4 Skrip, Langkah Pengujian, dan Verifikasi Integritas")
    add_body(
        doc,
        "Sebelum eksekusi penuh, dilakukan pengujian konektivitas dan CRUD dasar (scripts/smoke_test.py) serta dry-run 1.000 record untuk memvalidasi akurasi seluruh skrip. Selanjutnya, skrip benchmark_dynamodb.py dan benchmark_firestore.py menggunakan generator rencana beban kerja identik (scripts/benchmark_common.py, seed=42) agar daftar kunci dan parameter filter yang diuji 100% sama pada kedua basis data. Setiap basis data diuji sebanyak 3 pengulangan independen (dimulai dari kondisi tabel/koleksi bersih setiap run) untuk lima beban kerja:"
    )
    add_bullet(doc, "Memuat seluruh 100.000 record menggunakan batch write resmi masing-masing dengan 8 worker paralel (DynamoDB BatchWriteItem 25 item/batch = 4.000 batch; Firestore WriteBatch 400 dok/batch = 250 batch).", bold_prefix="1. Bulk Insert (100.000 record): ")
    add_bullet(doc, "Membaca 5.000 kunci paper_id acak secara sekuensial dengan konsistensi kuat (ConsistentRead=True pada DynamoDB dan konsistensi bawaan pada Firestore).", bold_prefix="2. Read by Key (5.000 operasi): ")
    add_bullet(doc, "Menjalankan 200 kueri filter komposit (primary_category == X AND year >= Y, limit 100 dokumen) menggunakan GSI_CategoryYear vs filter koleksi Firestore.", bold_prefix="3. Filter Query (200 kueri): ")
    add_bullet(doc, "Menjalankan 50 kueri agregasi jumlah paper per kategori primer (Select='COUNT' berpaginasi pada GSI DynamoDB vs fungsi native .count() Firestore).", bold_prefix="4. Aggregation COUNT (50 kueri): ")
    add_bullet(doc, "Memperbarui dua atribut (version_count dan last_indexed_at) pada 5.000 kunci paper_id acak identik.", bold_prefix="5. Partial Update (5.000 operasi): ")

    smoke_log = (
        "=== Kelompok 22 Benchmark Environment Smoke Test ===\n"
        "[DynamoDB] Connecting to http://dynamodb-local:8000 ...\n"
        "[DynamoDB] PASS — CRUD verified in 188.99 ms\n"
        "[Firestore] Connecting to firestore-emulator:8080 (project=demo-kel22-benchmark) ...\n"
        "[Firestore] PASS — CRUD verified in 1007.04 ms\n"
        "=== ALL CHECKS PASSED ===\n\n"
        "Post-100k Container Resource Snapshot (docker stats --no-stream):\n"
        f"{env['dynamodb_post100k_stats']}\n"
        f"{env['firestore_post100k_stats']}"
    )
    add_code_block(doc, "Listing 2. Bukti Verifikasi Konektivitas (Smoke Test) dan Pengukuran Memori Container Pasca-100k", smoke_log)
    add_body(
        doc,
        "Validasi kebenaran data lintas basis data menunjukkan kesamaan absolut pada keenam eksekusi (3 run DynamoDB + 3 run Firestore): seluruh 5.000/5.000 operasi read_by_key menemukan dokumen target, 200 kueri filter mengembalikan tepat 20.000 dokumen, dan total penjumlahan 50 kueri aggregation_count menghasilkan angka eksak 484.816 pada kedua basis data. Bukti visual lingkungan pengujian, verifikasi CRUD, inspeksi dokumen pada antarmuka Firebase Emulator, serta pengelolaan 24 referensi pada Mendeley ditunjukkan pada Gambar 1 hingga Gambar 4."
    )

    add_figure(
        doc,
        ss_dir / "ss1_docker_desktop_containers.png",
        "Gambar 1. Tangkapan Layar Docker Desktop Menampilkan Lingkungan Container Kelompok 22 Berjalan Aktif (Running 2/2).",
        width_inches=6.0,
    )
    add_figure(
        doc,
        ss_dir / "ss2_powershell_smoke_test.png",
        "Gambar 2. Tangkapan Layar PowerShell Menampilkan Status Healthy pada docker compose ps dan Keberhasilan Smoke Test CRUD Kedua Basis Data.",
        width_inches=6.0,
    )
    add_figure(
        doc,
        ss_dir / "ss3_firestore_emulator_ui.png",
        "Gambar 3. Tangkapan Layar Firebase Emulator Suite UI (localhost:4000/firestore) Menampilkan Koleksi arxiv_papers dan Struktur Dokumen Semi-Terstruktur.",
        width_inches=6.0,
    )
    add_figure(
        doc,
        ss_dir / "ss4_mendeley_library_24refs.png",
        "Gambar 4. Tangkapan Layar Mendeley Desktop Menampilkan 24 Referensi Ilmiah Terverifikasi (APA 7th Edition) yang Dikelola dari Berkas all_references.ris.",
        width_inches=6.0,
    )

    add_h2(doc, "4.5 Hasil Mentah (3× Pengulangan) dan Hasil Olahan (Tabel & Grafik 300 DPI)")
    add_body(
        doc,
        "Tabel 5 dan Tabel 6 menyajikan hasil mentah per pengulangan (Run 1, Run 2, dan Run 3) langsung dari berkas results/raw/dynamodb_runs.csv dan results/raw/firestore_runs.csv, sedangkan Tabel 7 merangkum statistik agregat rata-rata ± simpangan baku lintas tiga pengulangan."
    )

    def build_raw_rows(summary_dict: dict[str, Any]) -> list[list[str]]:
        out = []
        for r in summary_dict["per_run"]:
            out.append([
                f"Run {r['run']}",
                r["operation"],
                f"{r['total_ops']:,}",
                f"{r['total_wall_seconds']:.2f}",
                f"{r['throughput_ops_per_sec']:,.2f}",
                f"{r['latency_mean_ms']:.3f}",
                f"{r['latency_p95_ms']:.3f}",
                f"{r['latency_p99_ms']:.3f}",
            ])
        return out

    add_styled_table(
        doc,
        "Tabel 5. Hasil Mentah Eksperimen Amazon DynamoDB Local (100.000 Record, 3× Pengulangan)",
        ["Run", "Operasi", "Total Ops", "Wall (s)", "Throughput (ops/s)", "Mean (ms)", "p95 (ms)", "p99 (ms)"],
        build_raw_rows(ddb),
        col_widths_cm=[1.3, 3.1, 1.8, 1.6, 2.4, 1.9, 2.0, 1.9],
        font_size_pt=8.5,
        right_align_cols={2, 3, 4, 5, 6, 7},
    )

    add_styled_table(
        doc,
        "Tabel 6. Hasil Mentah Eksperimen Firebase Firestore Emulator (100.000 Record, 3× Pengulangan)",
        ["Run", "Operasi", "Total Ops", "Wall (s)", "Throughput (ops/s)", "Mean (ms)", "p95 (ms)", "p99 (ms)"],
        build_raw_rows(fs),
        col_widths_cm=[1.3, 3.1, 1.8, 1.6, 2.4, 1.9, 2.0, 1.9],
        font_size_pt=8.5,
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
        "Tabel 7. Hasil Olahan Komparatif Performansi (Rata-Rata ± Simpangan Baku, 3 Pengulangan)",
        ["Operasi", "Basis Data", "Wall Time (s)", "Throughput (ops/s)", "Mean Lat. (ms)", "p95 (ms)", "p99 (ms)"],
        summary_rows,
        col_widths_cm=[2.6, 2.9, 2.3, 2.8, 2.4, 1.5, 1.5],
        font_size_pt=8.5,
        right_align_cols={2, 3, 4, 5, 6},
    )

    add_figure(
        doc,
        charts_dir / "fig1_throughput_comparison.png",
        "Gambar 5. Perbandingan Throughput (Skala Logaritmik) antara Firebase Firestore Emulator dan Amazon DynamoDB Local pada Lima Operasi Benchmark (Rata-Rata ± SD, 3 Run).",
        width_inches=6.2,
    )
    add_figure(
        doc,
        charts_dir / "fig2_latency_percentiles.png",
        "Gambar 6. Perbandingan Latensi Mean, p95, dan p99 (ms) pada Operasi Read by Key, Filter Query, Aggregation COUNT, dan Partial Update.",
        width_inches=6.2,
    )
    add_figure(
        doc,
        charts_dir / "fig3_bulk_insert_time.png",
        "Gambar 7. Total Waktu Insert Massal (Bulk Load) untuk 100.000 Record arXiv + 384-Dim Embedding (Lebih Rendah Lebih Baik).",
        width_inches=4.9,
    )
    add_figure(
        doc,
        charts_dir / "fig4_latency_cdf.png",
        "Gambar 8. Kurva Distribusi Kumulatif (CDF) Latensi Run Terakhir yang Memperlihatkan Profil Tail-Latency p95 dan p99.",
        width_inches=6.2,
    )
    add_figure(
        doc,
        charts_dir / "fig6_storage_memory_comparison.png",
        "Gambar 9. Perbandingan Ukuran Penyimpanan Logis (MiB) dan Penggunaan Memori Puncak Container (GiB) Pasca-Pemuatan 100.000 Record.",
        width_inches=6.1,
    )

    add_h2(doc, "4.6 Analisis Kritis: Perbandingan Eksperimen Lokal vs. Literatur Cloud")
    add_body(
        doc,
        "Hasil eksperimen lokal 100.000 record mengungkapkan pola keunggulan yang terpolarisasi secara menarik sekaligus memperlihatkan perbedaan mendasar antara perilaku emulator satu-node lokal dan klaster cloud terdistribusi di literatur (Kim et al., 2023):"
    )
    add_bullet(
        doc,
        "Firestore Emulator memuat 100.000 dokumen dalam 21,23 ± 0,81 detik (4.715,75 ops/s), unggul 1,44× dari DynamoDB Local (30,67 ± 3,72 detik; 3.293,13 ops/s). Penyebab teknisnya ada dua: (a) batas WriteBatch Firestore sebesar 400 dokumen/batch hanya memerlukan 250 round-trip gRPC, sedangkan BatchWriteItem DynamoDB dibatasi 25 item/batch (4.000 round-trip HTTP); dan (b) GSI_CategoryYear dengan ProjectionType=ALL pada DynamoDB menggandakan penulisan dan kapasitas logis dari 271,87 MiB menjadi 543,75 MiB. Pada cloud produksi, DynamoDB mampu menyaingi atau melampaui kecepatan muat massal melalui puluhan partisi paralel tanpa aturan ramp-up 500/50/5 seperti Firestore (Elhemali et al., 2022; Bell et al., 2026).",
        bold_prefix="1. Insert Massal (Firestore 1,44× Lebih Cepat di Lokal): ",
    )
    add_bullet(
        doc,
        "Pada pembacaan kunci acak dan pembaruan parsial, Firestore Emulator mencatat rata-rata 1,60 ms (629 ops/s) dan 1,39 ms (747 ops/s), sedikit lebih cepat dibandingkan DynamoDB Local sebesar 1,74 ms (584 ops/s) dan 1,93 ms (526 ops/s). Perbedaan ~8–28% ini dipicu efisiensi serialisasi biner HTTP/2 gRPC pada SDK Firestore dibanding REST/JSON HTTP/1.1 pada boto3. Namun, di lingkungan cloud produksi, literatur menunjukkan pembalikan tren yang krusial: DynamoDB secara konsisten mempertahankan latensi single-digit millisecond (2–5 ms) berkat arsitektur router tanpa status dan opsi Eventually Consistent Read (Elhemali et al., 2022; Ferreira et al., 2025), sedangkan Cloud Firestore pada akses klien seluler/web umumnya mencatat latensi 120–140 ms karena konsensus replikasi Paxos lintas zona dan jarak RTT jaringan (Kot & Smołka, 2023; Bell et al., 2026).",
        bold_prefix="2. Read by Key & Update (Efek Protokol gRPC vs. Pembalikan di Cloud): ",
    )
    add_bullet(
        doc,
        "DynamoDB Local mengungguli Firestore Emulator secara telak dengan selisih 76× lebih cepat (16,39 ms / 61,11 q/s vs. 1.250,48 ms / 0,80 q/s). Penyebabnya sangat jelas: mesin SQLite di balik DynamoDB Local benar-benar membangun indeks B-tree komposit untuk GSI_CategoryYear sehingga pencarian berlangsung dalam kompleksitas O(log N + k), sedangkan Firestore Emulator lokal tidak mematerialisasi indeks komposit B-tree melainkan memindai seluruh 100.000 dokumen di memori secara linear O(N). Di Cloud Firestore produksi, kueri terindeks berjalan sebanding dengan ukuran result set (O(k)) karena indeks komposit dimaterialisasi di lapisan penyimpanan Spanner (Bell et al., 2026).",
        bold_prefix="3. Filter Query Komposit (DynamoDB 76× Lebih Cepat — Kesenjangan Indeks Emulator): ",
    )
    add_bullet(
        doc,
        "Sebaliknya, pada kueri hitung kategori, fungsi native .count() Firestore (1.210,79 ms, p95 1.355 ms) unggul 3,2× secara rata-rata dan 10× pada p95 dibanding DynamoDB Local (3.878,10 ms, p95 13.643 ms). Temuan ini mencerminkan realitas arsitektur produksi secara akurat: DynamoDB tidak memiliki agregator sisi server, sehingga Select='COUNT' pada GSI berproyeksi ALL terikat batas evaluasi 1 MB per halaman dan memaksa puluhan iterasi paginasi sekuensial untuk kategori besar seperti cs.LG (23.518 item). Temuan empiris ini mengonfirmasi argumen Semma (2023) mengenai efisiensi agregasi sisi server Firestore.",
        bold_prefix="4. Aggregation COUNT (Firestore 3,2× Lebih Cepat & 10× Lebih Baik di p95): ",
    )
    add_bullet(
        doc,
        "Pasca-pemuatan 100.000 record, RAM puncak container DynamoDB Local mencapai 2,83 GiB (80,8% kuota) dibanding Firestore Emulator sebesar 2,48 GiB (70,9%). Selisih ~350 MiB tersebut berkorespondensi langsung dengan duplikasi item 271,87 MiB pada GSI_CategoryYear (total penyimpanan logis DynamoDB 543,75 MiB vs. estimasi dokumen Firestore 279,02 MiB).",
        bold_prefix="5. Jejak Penyimpanan dan Memori Container: ",
    )

    # =========================================================================
    # BAB 5: ANALISIS KEBUTUHAN AI DAN STUDI KASUS
    # =========================================================================
    add_h1(doc, "BAB 5. ANALISIS KEBUTUHAN SISTEM AI DAN STUDI KASUS", page_break_before=True)

    add_h2(doc, "5.1 Pemetaan terhadap Lima Kebutuhan Pipeline AI")
    add_body(
        doc,
        "Berdasarkan profil arsitektur (Bab 2–3), sintesis literatur MLOps/RAG/Agent Memory, dan bukti eksperimen 100.000 record (Bab 4), kedua basis data dipetakan terhadap lima tahapan utama pipeline AI modern:"
    )

    add_bullet(
        doc,
        "Firestore lebih nyaman untuk menyimpan katalog metadata semi-terstruktur dan korpus teks eksploratif skala kecil–menengah berkat batas dokumen 1 MiB (2,5× DynamoDB), array bersarang fleksibel, serta agregasi count() sisi server (terbukti 3,2× lebih cepat di eksperimen kami) (Semma, 2023; Kreuzberger et al., 2023). Untuk penyerapan metadata pelatihan berkecepatan sangat tinggi dan berkas mentah besar, Amazon DynamoDB yang dipasangkan dengan Amazon S3 merupakan pilihan lebih stabil.",
        bold_prefix="1. Penyimpanan Data Latih dan Metadata: ",
    )
    add_bullet(
        doc,
        "Cloud Firestore menyediakan tipe VectorValue (≤2.048 dimensi) dan pencarian KNN native (findNearest) dengan pre-filtering metadata, sehingga ideal untuk aplikasi RAG terpadu skala kecil–menengah (<1 juta dokumen) tanpa mengelola basis data tambahan (Huang & Huang, 2026; Wu et al., 2026). Amazon DynamoDB tidak memiliki pencarian vektor native; ia hanya menyimpan embedding biner (1.536 byte) untuk hidrasi dokumen cepat dan wajib dipasangkan dengan mesin vektor khusus via Streams. Untuk skala puluhan juta vektor yang membutuhkan tuning indeks HNSW dan kontrol recall ketat, survei Pan, Wang, & Li (2024) dan Nandi et al. (2026) menegaskan perlunya dedicated Vector DBMS seperti Qdrant atau Milvus.",
        bold_prefix="2. Vector Search dan Retrieval-Augmented Generation (RAG): ",
    )
    add_bullet(
        doc,
        "Amazon DynamoDB unggul mutlak untuk peran Online Feature Store dan inference cache. Pembacaan kunci tunggal yang deterministik (terbukti mean 1,74 ms / p99 3,64 ms pada eksperimen kami dan 2–5 ms di cloud produksi; Elhemali et al., 2022), tunable consistency (Ferreira et al., 2025), kapasitas On-Demand instan, serta opsi DAX mikrodetik memenuhi syarat kesegaran dan latensi inferensi ketat yang dijabarkan oleh Liu et al. (2023) dan Wooders et al. (2023). Sebaliknya, aturan ramp-up 500/50/5 dan batas 1 tulis/detik per dokumen pada Firestore berisiko memicu throttling saat lonjakan inferensi.",
        bold_prefix="3. Feature Store dan Inferensi Real-Time: ",
    )
    add_bullet(
        doc,
        "Keduanya tidak dirancang untuk traversal graf multi-hop. Pemodelan graf via subcollection di Firestore memicu ledakan pembacaan rekursif N+1 yang mahal (Semma, 2023). DynamoDB masih sanggup melayani lookup relasi 1-hop secara cepat menggunakan pola Adjacency List pada Single-Table Design, namun untuk penalaran multi-hop GraphRAG (≥3 hop) dan penyatuan LLM–Knowledge Graph, basis data graf native seperti Neo4j tetap wajib digunakan (Peng et al., 2026; Pan et al., 2024).",
        bold_prefix="4. Knowledge Graph dan GraphRAG: ",
    )
    add_bullet(
        doc,
        "Agen berbasis LLM membutuhkan pembagian memori berlapis (Zhang et al., 2025). Firebase Firestore sangat unggul pada lapisan interaksi pengguna—mendorong riwayat percakapan, status penalaran agen, dan kolaborasi tim secara real-time melalui onSnapshot lengkap dengan cache offline (Bell et al., 2026). Di sisi lain, Amazon DynamoDB jauh lebih tangguh untuk short-term session memory, checkpointing langkah agen (PK=session_id, SK=timestamp#step), serta logging telemetri bervolume tinggi karena mendukung penghapusan otomatis gratis lewat TTL dan pengaliran analitik asinkron via DynamoDB Streams.",
        bold_prefix="5. Logging, Monitoring, dan Memori Agen AI: ",
    )

    add_styled_table(
        doc,
        "Tabel 8. Matriks Rekomendasi Kesesuaian Firebase Firestore vs. Amazon DynamoDB pada Pipeline AI",
        ["Kebutuhan Pipeline AI", "Firebase Firestore", "Amazon DynamoDB", "Rekomendasi Utama"],
        [
            ["Data Latih & Metadata", "Tinggi (4/5)", "Menengah–Tinggi (3,5/5)", "Firestore (katalog eksploratif & agregasi); DynamoDB + S3 (high-velocity ingestion)"],
            ["Vector Search & RAG", "Tinggi <1M dok (4/5)", "Tidak Native (1/5)", "Firestore (RAG all-in-one skala menengah); Qdrant/Milvus untuk skala masif"],
            ["Feature Store & Inferensi", "Terbatas (2/5)", "Sangat Tinggi (5/5)", "Amazon DynamoDB (+ DAX jika butuh sub-milidetik)"],
            ["Knowledge Graph / GraphRAG", "Rendah (1/5)", "1-Hop Saja (2/5)", "Native Graph DB (Neo4j/Neptune); DynamoDB terbatas pada 1-hop adjacency"],
            ["Logging & Memori Agen", "Tinggi — Live UI (4/5)", "Sangat Tinggi — State/TTL (5/5)", "Hybrid: Firestore (live chat/kolaborasi) + DynamoDB (checkpoints, TTL, telemetry)"],
        ],
        col_widths_cm=[3.6, 3.0, 3.2, 6.2],
        font_size_pt=8.8,
    )

    add_h2(doc, "5.2 Studi Kasus Bonus: Real-Time Collaborative AI Research Copilot")
    add_body(
        doc,
        "Untuk mengontekstualisasikan hasil benchmark korpus 100.000 paper arXiv kami, dirancang arsitektur polyglot persistence bagi platform Real-Time Collaborative AI Research Copilot—sebuah asisten riset berbasis Multi-Agent RAG bagi peneliti dan mahasiswa untuk menelusuri literatur ilmiah, berkolaborasi menyusun anotasi secara langsung, menerima rekomendasi paper personal real-time, serta melacak jejaring sitasi lintas makalah."
    )
    add_figure(
        doc,
        charts_dir / "fig5_hybrid_ai_architecture.png",
        "Gambar 10. Arsitektur Polyglot Persistence yang Direkomendasikan untuk Studi Kasus Real-Time Collaborative AI Research Copilot.",
        width_inches=6.2,
    )
    add_body(
        doc,
        "Dalam arsitektur pada Gambar 10, setiap penyimpanan menempati peran yang paling sesuai dengan kekuatan arsitekturalnya: (1) Firebase Firestore mengelola ruang kerja kolaboratif, sinkronisasi chat agen via onSnapshot, dukungan baca offline, katalog metadata semi-terstruktur, dan pencarian vektor untuk koleksi pribadi tim; (2) Amazon DynamoDB melayani Online Feature Store profil peneliti serta semantic inference cache berlatensi <5 ms, menyimpan checkpoint eksekusi multi-agent ber-TTL 24 jam, dan menyerap log token/latensi LLM ber-TTL 30 hari menuju pipeline monitoring melalui DynamoDB Streams; serta (3) komponen spesialis pendamping menutup keterbatasan keduanya—Qdrant/Milvus mengindeks HNSW ratusan ribu potongan teks arXiv untuk recall tinggi (Pan, Wang, & Li, 2024), Neo4j mengeksekusi penelusuran graf sitasi multi-hop GraphRAG (Peng et al., 2026), dan S3/GCS menyimpan berkas PDF penuh di luar batas 400 KB/1 MiB."
    )

    # =========================================================================
    # BAB 6: KESIMPULAN DAN KENDALA YANG DIHADAPI
    # =========================================================================
    add_h1(doc, "BAB 6. KESIMPULAN DAN KENDALA YANG DIHADAPI", page_break_before=True)

    add_h2(doc, "6.1 Kesimpulan")
    add_body(
        doc,
        "Kajian sistematis terhadap 24 literatur ilmiah terkini serta eksperimen empiris terkontrol pada 100.000 publikasi arXiv (+ embedding 384 dimensi) membuktikan bahwa Firebase Firestore dan Amazon DynamoDB memiliki spesialisasi yang saling melengkapi dalam ekosistem AI modern, bukan saling meniadakan. Secara empiris pada lingkungan lokal berparitas in-memory, Firestore unggul pada kecepatan bulk insert (4.716 vs. 3.293 ops/s), latensi point lookup/update via gRPC (1,60/1,39 ms vs. 1,74/1,93 ms), efisiensi jejak penyimpanan (279 vs. 544 MiB), memori container (2,48 vs. 2,83 GiB), dan agregasi COUNT sisi server (3,2× lebih cepat; 10× lebih baik pada p95). Sebaliknya, DynamoDB unggul telak 76× pada filter komposit terindeks GSI (16,39 vs. 1.250,48 ms) serta pada lingkungan cloud produksi menawarkan keunggulan krusial berupa latensi single-digit millisecond yang dapat diprediksi, tunable consistency, kapasitas On-Demand instan, dan fitur TTL/Streams gratis. Oleh sebab itu, sistem AI modern disarankan mengadopsi strategi polyglot persistence: Firestore pada lapisan pengalaman kolaboratif real-time dan RAG skala menengah, DynamoDB pada lapisan online feature store, memori sesi agen, dan telemetri MLOps, serta basis data vektor/graf khusus bila skala pencarian semantik dan penalaran relasional menuntutnya."
    )

    add_h2(doc, "6.2 Kendala Teknis yang Dihadapi dan Solusi")
    add_bullet(doc, "Pada tahap instalasi awal, container amazon/dynamodb-local gagal membuka berkas SQLite (SQLiteException [14]) karena volume Docker termuat dengan kepemilikan root sementara proses container berjalan sebagai pengguna non-root. Solusi: menyesuaikan izin user pada docker-compose.yml dan beralih ke mode -inMemory agar setara dengan Firestore Emulator.", bold_prefix="1. Izin Volume SQLite pada DynamoDB Local: ")
    add_bullet(doc, "Pada uji coba awal (dry-run 1.000 record), DynamoDB mode disk (-dbPath) memakan 19,7 detik akibat fsync SQLite pada virtual disk WSL2, sedangkan Firestore Emulator beroperasi di memori (0,55 detik). Solusi: menyelaraskan keduanya ke mode in-memory dengan kuota CPU/RAM/JVM identik dan eksekusi sekuensial terisolasi agar perbandingan adil secara metodologis.", bold_prefix="2. Asimetri Mode Disk vs. In-Memory: ")
    add_bullet(doc, "Pembangkitan 100.000 embedding all-MiniLM-L6-v2 dengan 16 thread ONNX bersamaan dengan container basis data aktif sempat memicu restart mesin WSL2. Solusi: merombak prepare_dataset.py menjadi pipeline bertahap dengan checkpoint resumable per 10.000 record (threads=4, batch_size=64) dan mematikan container DB selama persiapan data hingga selesai bersih dalam 23,6 menit.", bold_prefix="3. Lonjakan Memori/CPU WSL2 saat Embedding 100k Record: ")
    add_bullet(doc, "Firestore Emulator lokal tidak mematerialisasi composite B-tree index sehingga kueri filter komposit dieksekusi sebagai pemindaian linear O(N) (~1,25 detik). Solusi: tetap melaporkan angka aktual secara jujur dan menganalisis perbedaannya secara kritis terhadap arsitektur produksi Cloud Firestore berbasis Spanner (Bell et al., 2026).", bold_prefix="4. Keterbatasan Indeks Komposit pada Firestore Emulator: ")

    # =========================================================================
    # BAB 7: KONTRIBUSI ANGGOTA & PERNYATAAN PENGGUNAAN AI GENERATIF
    # =========================================================================
    add_h1(doc, "BAB 7. KONTRIBUSI ANGGOTA DAN PERNYATAAN PENGGUNAAN AI GENERATIF", page_break_before=False)

    add_h2(doc, "7.1 Kontribusi Setiap Anggota")
    add_styled_table(
        doc,
        "Tabel 9. Rincian Kontribusi Anggota Kelompok 22",
        ["Nama & NIM", "Fokus Utama & Rincian Kontribusi"],
        [
            [
                "Immanuel Alexander Tambunan\n(12S24034)",
                "Penanggung jawab utama Amazon DynamoDB (profil Dimensi 1–7, pemetaan skema PK/GSI, implementasi & eksekusi benchmark_dynamodb.py); orkestrasi Docker Compose, instalasi lingkungan eksperimen, pembangunan dataset 100k arXiv + embedding, analisis statistik & grafik 300 DPI, manajemen repositori GitHub, serta penulisan bersama Laporan dan Paper JICSA.",
            ],
            [
                "Choqy Pananda Sirait\n(12S24012)",
                "Penanggung jawab utama Firebase Firestore (profil Dimensi 1–7, pemetaan skema koleksi & composite index, implementasi & validasi benchmark_firestore.py); kurasi dan pengelolaan 24 referensi ilmiah APA 7th Edition melalui Mendeley Reference Manager, penyusunan sintesis literatur & analisis kebutuhan AI (studi kasus), serta penulisan dan peninjauan bersama Laporan dan Paper JICSA.",
            ],
        ],
        col_widths_cm=[4.8, 11.2],
        font_size_pt=9.5,
    )

    add_h2(doc, "7.2 Pernyataan Penggunaan AI Generatif")
    add_body(
        doc,
        "Sesuai ketentuan integritas akademik mata kuliah 12S3102 Basis Data Lanjut, Kelompok 22 menyatakan secara transparan bahwa kami memanfaatkan bantuan alat AI generatif (Antigravity / model Gemini) selama pengerjaan proyek ini dengan batasan berikut:"
    )
    add_bullet(doc, "Digunakan untuk membantu memperdalam pemahaman konsep arsitektur terdistribusi (Paxos, Spanner, B-tree/LSM, CAP/PACELC), membantu penulisan serta debugging skrip Python/Docker eksperimen (prepare_dataset.py, benchmark_dynamodb.py, benchmark_firestore.py, analyze_results.py), merancang struktur kerangka dokumen, dan memperbaiki tata bahasa akademik Bahasa Indonesia maupun Bahasa Inggris.", bold_prefix="Bagian yang Dibantu: ")
    add_bullet(doc, "Seluruh 24 referensi ilmiah diverifikasi langsung judul, penulis, jurnal, tahun, dan tautan DOI/URL resminya melalui pencarian literatur serta diimpor ke Mendeley Reference Manager. Seluruh angka performansi (Tabel 5–7 dan Gambar 5–9) dihasilkan sepenuhnya dari eksekusi eksperimen nyata terhadap 100.000 publikasi arXiv pada mesin lokal kami tanpa rekayasa data. Kedua anggota meninjau ulang, mengedit, dan bertanggung jawab penuh atas keseluruhan isi Laporan, Paper JICSA, serta kode sumber di repositori GitHub.", bold_prefix="Proses Pemeriksaan dan Validasi oleh Tim: ")

    # =========================================================================
    # DAFTAR PUSTAKA (APA 7TH — 24 REFERENSI TERVERIFIKASI)
    # =========================================================================
    add_h1(doc, "DAFTAR PUSTAKA", page_break_before=True)
    refs = [
        ("Ahmed, J., Karpenko, A., Tarasyuk, O., Gorbenko, A., & Sheikh-Akbari, A. (2023). Consistency issue and related trade-offs in distributed replicated systems and databases: A review. ", "Radioelectronic and Computer Systems", ", (2), 171–179. https://doi.org/10.32620/reks.2023.2.14"),
        ("Barnhart, B., Brooker, M., Chinenkov, D., Hooper, T., Im, J., Jha, P. C., Kraska, T., Kurakula, A., Kuznetsov, A., McAlister, G., Muthukrishnan, A., Narayanan, A., Terry, D., Urgaonkar, B., & Yan, J. (2024). Resource management in Aurora Serverless. ", "Proceedings of the VLDB Endowment, 17", "(12), 4038–4050. https://doi.org/10.14778/3685800.3685825"),
        ("Bell, M., Gay, D., Jacobsson, P., Kesavan, R., Lal, N., Li, X., & Wu, H. (2026). The Live Database: Firestore's scalable and consistent realtime queries. ", "Proceedings of the VLDB Endowment, 19", "(12), 4130–4142. https://doi.org/10.14778/3827998.3828021"),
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
        ("Semma, B. (2023). Cloud computing: Google Firebase Firestore optimization analysis. ", "Indonesian Journal of Electrical Engineering and Computer Science, 29", "(3), 1719–1728. https://doi.org/10.11591/ijeecs.v29.i3.pp1719-1728"),
        ("Wooders, S., Mo, X., Narang, A., Lin, K., Stoica, I., Hellerstein, J. M., Crooks, N., & Gonzalez, J. E. (2023). RALF: Accuracy-aware scheduling for feature store maintenance. ", "Proceedings of the VLDB Endowment, 17", "(3), 563–576. https://doi.org/10.14778/3632093.3632116"),
        ("Wu, S., Xiong, Y., Cui, Y., Wu, H., Chen, C., Yuan, Y., Huang, L., Liu, X., Kuo, T.-W., Guan, N., & Xue, C. J. (2026). Retrieval-augmented generation for natural language processing: A survey. ", "Artificial Intelligence Review, 59", ", 192. https://doi.org/10.1007/s10462-026-11605-7"),
        ("Zhang, Z.-Y., Dai, Q.-Y., Bo, X.-H., Ma, C., Li, R., Chen, X., Zhu, J.-M., Dong, Z.-H., & Wen, J.-R. (2025). A survey on the memory mechanism of large language model-based agents. ", "ACM Transactions on Information Systems, 43", "(6), 1–47. https://doi.org/10.1145/3748302"),
    ]
    for ref in refs:
        add_apa_reference(doc, ref)

    # =========================================================================
    # LAMPIRAN: REPOSITORI GITHUB & REPRODUKTIBILITAS
    # =========================================================================
    add_h1(doc, "LAMPIRAN A. TAUTAN REPOSITORI GITHUB DAN ARTEFAK REPRODUKTIBILITAS")
    add_body(doc, "Tautan Repositori Resmi: https://github.com/ImmanuelTambunan/nosql-ai-kel22-benchmark-firestore-dynamodb")
    add_styled_table(
        doc,
        "Tabel 10. Inventaris Berkas Reproduktibilitas pada Repositori GitHub Kelompok 22",
        ["Berkas / Direktori", "Fungsi Utama"],
        [
            ["docker-compose.yml & docker/", "Definisi container Amazon DynamoDB Local 2.5.3, Firebase Firestore Emulator 13.29.1, dan Python 3.11 Benchmark Runner dengan batas sumber daya identik."],
            ["scripts/prepare_dataset.py", "Streaming 100.000 paper arXiv CS/AI dari HuggingFace + generasi 384-dim all-MiniLM-L6-v2 embeddings secara resumable (seed=42)."],
            ["scripts/benchmark_common.py", "Pembangkit rencana workload deterministik, perhitungan mean/SD/p50/p95/p99, dan serialisasi JSON/CSV seragam."],
            ["scripts/benchmark_dynamodb.py", "Suite pengujian 5 operasi × 3 run untuk Amazon DynamoDB Local (penanggung jawab: Immanuel Alexander Tambunan)."],
            ["scripts/benchmark_firestore.py", "Suite pengujian 5 operasi × 3 run untuk Firebase Firestore Emulator (penanggung jawab: Choqy Pananda Sirait)."],
            ["scripts/analyze_results.py & generate_architecture_diagram.py", "Generator tabel komparatif CSV/MD serta 6 grafik publikasi resolusi 300 DPI."],
            ["results/raw/ & results/charts/", "Seluruh data mentah 3× pengulangan (CSV/JSON), dataset_summary.json, environment_specs.json, dan 6 grafik PNG 300 DPI."],
            ["docs/screenshots/", "Empat tangkapan layar bukti asli: Docker Desktop, PowerShell smoke test, Firebase Emulator UI, dan pustaka Mendeley 24 referensi."],
            ["references/all_references.ris & .bib", "24 referensi ilmiah terverifikasi (91,7% jurnal 2021–2026) siap impor ke Mendeley Reference Manager."],
        ],
        col_widths_cm=[5.2, 10.8],
        font_size_pt=9.0,
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_path))
    print(f"Successfully generated Report DOCX: {out_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=str, default="/workspace")
    parser.add_argument("--out", type=str, default="/workspace/results/BDL_Kelompok22_Laporan.docx")
    args = parser.parse_args()
    build_report(Path(args.repo_root), Path(args.out))
