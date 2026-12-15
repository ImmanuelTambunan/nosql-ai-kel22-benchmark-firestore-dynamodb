# NoSQL Benchmark for AI Workloads: Firebase Firestore vs. Amazon DynamoDB

Repositori resmi **Kelompok 22** untuk tugas proyek akhir mata kuliah **12S3102 — Basis Data Lanjut**, Fakultas Informatika dan Teknik Elektro (FITE), Institut Teknologi Del.

## Anggota Kelompok & Pembagian Peran

| Nama | NIM | Email | Penanggung Jawab Utama |
| :--- | :---: | :--- | :--- |
| **Immanuel Alexander Tambunan** | `12S24034` | `nuelimmanuel29@gmail.com` | **Amazon DynamoDB** |
| **Choqy Pananda Sirait** | `12S24012` | `choqypenandasirait@gmail.com` | **Firebase Firestore** |

> Analisis komparatif 8 dimensi, desain eksperimen, analisis kebutuhan AI, serta penulisan Laporan & Paper JICSA disusun bersama oleh kedua anggota.

---

## Ringkasan Proyek

- **Basis Data yang Dibandingkan**:
  1. **Firebase Firestore** (*Serverless Document Store*, Google Cloud)
  2. **Amazon DynamoDB** (*Serverless Key-Value / Document Store*, Amazon Web Services)
- **Dataset Eksperimen**: Subset deterministik **100.000 publikasi AI/CS** dari **arXiv Scientific Papers Metadata** (`Cornell-University/arxiv`) diperkaya dengan *dense vector embeddings* **384 dimensi** (`sentence-transformers/all-MiniLM-L6-v2`).
- **Operasi Benchmark Wajib (≥3× pengulangan)**:
  1. `Insert / Bulk Load` (100.000 dokumen/item)
  2. `Read by Key` (*point lookup*)
  3. `Query with Filter / Aggregation` (filter berdasarkan `primary_category` + rentang `year`, serta agregasi hitung per kategori)
  4. `Update` (pembaruan atribut metadata/skor secara parsial)
- **Studi Kasus AI (Arsitektur Hybrid)**: *Real-Time Collaborative AI Research Copilot* (Multi-Agent RAG + Online Feature Store).
- **Gaya Sitasi**: APA 7th Edition (dikelola via Mendeley).

---

## Struktur Repositori

```text
nosql-ai-kel22-benchmark-firestore-dynamodb/
├── docker-compose.yml              # Orkestrasi adil Firestore Emulator, DynamoDB Local, & Benchmark Runner
├── docker/
│   ├── firestore/                  # Dockerfile, firebase.json, .firebaserc, & firestore.indexes.json
│   └── benchmark/                  # Dockerfile & dependensi Python 3.11 runner
├── scripts/
│   ├── smoke_test.py               # Uji konektivitas & CRUD dasar kedua basis data
│   ├── prepare_dataset.py          # Stream 100k arXiv CS/AI + 384-dim all-MiniLM-L6-v2 embeddings
│   ├── benchmark_common.py         # Utilitas workload deterministik, statistik p50/p95/p99, & agregasi
│   ├── benchmark_dynamodb.py       # Benchmark 4 operasi + agregasi Amazon DynamoDB (Immanuel)
│   ├── benchmark_firestore.py      # Benchmark 4 operasi + agregasi Firebase Firestore (Choqy)
│   ├── analyze_results.py          # Generator tabel komparatif & 4 grafik publikasi 300 DPI
│   ├── run_all.py                  # Orkestrator sekuensial seluruh eksperimen (fair non-competing runs)
│   └── collect_env_specs.ps1       # Pengambil snapshot CPU, RAM, OS, Docker stats, & ukuran disk
├── references/
│   ├── week1_references.bib        # 14 referensi terverifikasi (BibTeX untuk Mendeley)
│   └── week1_references.ris        # 14 referensi terverifikasi (RIS untuk Mendeley)
├── data/                           # Lokasi dataset Parquet lokal (diabaikan Git)
├── results/
│   ├── raw/                        # Output CSV/JSON mentah (3x pengulangan + environment_specs.json)
│   └── charts/                     # Grafik hasil olahan (300 DPI PNG)
└── docs/
    └── Minggu1_Rencana_Benchmark_Kel22.md
```

---

## Kontrol Keadilan Eksperimen (*Fair Benchmark Setup*)

Baik Firebase Firestore maupun Amazon DynamoDB merupakan *proprietary managed cloud database*. Untuk menjamin perbandingan yang adil, transparan, dan dapat direproduksi pada mesin yang sama sesuai ketentuan modul, eksperimen lokal dijalankan menggunakan **official emulator/local runtime** di dalam Docker dengan batas sumber daya yang **identik**:

| Parameter | Firebase Firestore Emulator | Amazon DynamoDB Local |
| :--- | :--- | :--- |
| Image / Runtime | `eclipse-temurin:21-jre` + `firebase-tools@13.29.1` | `amazon/dynamodb-local:2.5.3` |
| CPU Limit | `2.0` vCPU | `2.0` vCPU |
| Memory Limit | `4 GB` | `4 GB` |
| JVM Heap | `-Xms512m -Xmx2048m` | `-Xms512m -Xmx2048m` |
| Port | `8080` (API), `4000` (Emulator UI) | `8000` (API) |

> *Catatan Kritis*: Perbedaan karakteristik antara emulator lokal dan arsitektur *managed cloud* produksi di literatur (Bell et al., 2026; Elhemali et al., 2022) akan dibahas secara mendalam pada bagian Diskusi di Laporan dan Paper.

---

## Cara Menjalankan (Quick Start)

### Prasyarat
- **Docker Desktop** (v24+ dengan Docker Compose v2)
- **Git**

### 1. Jalankan Kedua Basis Data
```bash
docker compose up -d --build
```

Verifikasi kedua container berjalan sehat:
```bash
docker compose ps
```

### 2. Jalankan *Smoke Test* (Uji Koneksi & CRUD)
```bash
docker compose --profile bench run --rm benchmark-runner python scripts/smoke_test.py
```

### 3. Siapkan Dataset 100.000 Record arXiv + 384-Dim Embeddings
```bash
# Uji cepat 1.000 record terlebih dahulu (opsional, ~15 detik):
docker compose --profile bench run --rm benchmark-runner python scripts/prepare_dataset.py --records 1000 --dry-run-vectors --output data/arxiv_1k_test.parquet

# Dataset resmi 100.000 paper AI/CS + embedding nyata all-MiniLM-L6-v2:
docker compose --profile bench run --rm benchmark-runner python scripts/prepare_dataset.py --records 100000 --seed 42
```

### 4. Jalankan Eksperimen Benchmark Penuh (3× Pengulangan) & Analisis Grafik 300 DPI
```bash
# Dry-run 1.000 record (1x run) untuk memastikan pipeline mulus:
docker compose --profile bench run --rm benchmark-runner python scripts/run_all.py --dataset data/arxiv_1k_test.parquet --limit 1000 --runs 1 --read-ops 200 --update-ops 200 --filter-ops 30 --agg-ops 10

# Benchmark resmi 100.000 record (3x pengulangan independen):
docker compose --profile bench run --rm benchmark-runner python scripts/run_all.py --dataset data/arxiv_100k.parquet --runs 3
```

### 5. Ambil Snapshot Spesifikasi Mesin, RAM Container, & Ukuran Disk
Jalankan di PowerShell host tepat setelah benchmark selesai (saat container masih menyala):
```powershell
.\scripts\collect_env_specs.ps1
```

### 6. Hentikan Lingkungan
```bash
docker compose down
# Tambahkan -v jika ingin mereset volume data:
# docker compose down -v
```

---

## Alur Kolaborasi Git (Immanuel & Choqy)

Identitas Git masing-masing anggota:
- **Immanuel (Amazon DynamoDB):** `user.name = ImmanuelTambunan`, `user.email = immannueltambunan@gmail.com` → branch `feat/dynamodb-immanuel`
- **Choqy (Firebase Firestore):** `user.name = ChoqySirait`, `user.email = krisky325@gmail.com` → branch `feat/firestore-choqy`

Alur kerja bersih agar riwayat *commit* kedua anggota tercatat autentik dan seimbang di GitHub:
1. Branch `main` hanya menerima *merge* kode/dokumen yang sudah diverifikasi.
2. Masing-masing anggota mengerjakan & melakukan *commit* dari akun GitHub sendiri pada branch masing-masing, lalu membuka *Pull Request* ke `main`.
3. Gunakan pesan *commit* konvensional, misalnya:
   - `feat(dynamodb): add 100k bulk load and GSI benchmark script`
   - `feat(firestore): add composite filter and server-side count benchmark script`
   - `docs(week1): add verified literature list and dataset schema`
