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
│   ├── analyze_results.py          # Generator tabel komparatif & grafik publikasi 300 DPI
│   ├── run_all.py                  # Orkestrator sekuensial seluruh eksperimen (fair non-competing runs)
│   ├── collect_env_specs.ps1       # Pengambil snapshot CPU, RAM, OS, Docker stats, & ukuran disk
│   ├── run_v2.ps1                  # Orkestrator benchmark v2: restart container, isolasi, memory.peak
│   ├── benchmark_v2.py             # Satu varian x satu blok (GSI ALL/KEYS_ONLY/tanpa GSI, batch 25/400)
│   ├── analyze_v2.py               # Rasio berpasangan + CI 95%, COUNT per kategori, data + indeks
│   └── analyze_count_v1.py         # Analisis ulang COUNT per kategori dari data v1
├── references/
│   ├── all_references.bib / .ris   # 24 referensi (BibTeX dan RIS untuk Mendeley)
│   └── week1_references.bib / .ris # 14 referensi awal (Minggu 1)
├── data/                           # Lokasi dataset Parquet lokal (diabaikan Git)
├── results/
│   ├── raw/                        # Output v1: CSV/JSON mentah (3x pengulangan + environment_specs.json)
│   ├── v1_count_per_kategori/      # Analisis ulang COUNT v1 menurut ukuran kategori
│   ├── v2/                         # Output benchmark v2 (raw/ dan summary/)
│   └── charts/                     # Grafik hasil olahan (300 DPI PNG)
└── docs/
    └── Minggu1_Rencana_Benchmark_Kel22.md
```

---

## Kontrol Keadilan Eksperimen (*Fair Benchmark Setup*)

Baik Firebase Firestore maupun Amazon DynamoDB merupakan *proprietary managed cloud database*. Untuk menjamin perbandingan yang adil, transparan, dan dapat direproduksi pada mesin yang sama sesuai ketentuan modul, eksperimen lokal dijalankan secara **sekuensial terisolasi** menggunakan **official emulator/local runtime** di dalam Docker dengan batas sumber daya dan mode eksekusi (*in-memory parity*) yang **identik**:

| Parameter | Firebase Firestore Emulator | Amazon DynamoDB Local |
| :--- | :--- | :--- |
| Image / Runtime | `eclipse-temurin:21-jre` + `firebase-tools@13.29.1` | `amazon/dynamodb-local:2.5.3` (`-sharedDb -inMemory`) |
| CPU Limit | `2.0` vCPU | `2.0` vCPU |
| Memory Limit | `3.5 GiB` (`3584m`) | `3.5 GiB` (`3584m`) |
| JVM Heap | `-Xms512m -Xmx2560m` | `-Xms512m -Xmx2560m` |
| Port | `8080` (API), `4000` (Emulator UI) | `8000` (API) |

## Ringkasan Hasil Benchmark Resmi (100.000 Record arXiv, 3× Pengulangan)

Diukur pada host **AMD Ryzen 7 7435HS (8C/16T), 15,82 GB RAM, Windows 11 + WSL2, Docker 29.10.2**:

| Operasi | Basis Data | Ops/Run | Wall Time (s) | Throughput (ops/s) | Mean Lat. (ms) | p95 (ms) | p99 (ms) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `bulk_insert` | Firebase Firestore | 100.000 | 21,23 ± 0,81 | 4.715,75 ± 179,35 | 673,83 ± 25,76 | 1006,19 | 1406,18 |
| `bulk_insert` | Amazon DynamoDB | 100.000 | 30,67 ± 3,72 | 3.293,13 ± 401,02 | 61,20 ± 7,44 | 102,43 | 132,47 |
| `read_by_key` | Firebase Firestore | 5.000 | 8,05 ± 1,11 | 629,18 ± 88,88 | 1,60 ± 0,22 | 2,38 | 2,95 |
| `read_by_key` | Amazon DynamoDB | 5.000 | 8,71 ± 1,49 | 584,39 ± 90,89 | 1,74 ± 0,30 | 2,67 | 3,64 |
| `filter_query` | Firebase Firestore | 200 | 250,12 ± 12,77 | 0,80 ± 0,04 | 1250,48 ± 63,82 | 1361,88 | 1458,93 |
| `filter_query` | Amazon DynamoDB | 200 | 3,28 ± 0,24 | 61,11 ± 4,54 | 16,39 ± 1,18 | 18,19 | 24,75 |
| `aggregation_count` | Firebase Firestore | 50 | 60,55 ± 5,07 | 0,83 ± 0,07 | 1210,79 ± 101,42 | 1355,43 | 1400,39 |
| `aggregation_count` | Amazon DynamoDB | 50 | 193,91 ± 13,30 | 0,26 ± 0,02 | 3878,10 ± 265,93 | 13643,00 | 13901,82 |
| `partial_update` | Firebase Firestore | 5.000 | 6,96 ± 1,78 | 746,57 ± 167,97 | 1,39 ± 0,35 | 2,08 | 2,59 |
| `partial_update` | Amazon DynamoDB | 5.000 | 9,69 ± 1,59 | 526,21 ± 91,35 | 1,93 ± 0,32 | 2,68 | 3,34 |

- **Penyimpanan & Memori Pasca-100k:** DynamoDB `543,75 MiB` (tabel `271,87 MiB` + GSI `271,87 MiB`), RAM puncak `2,83 GiB / 3,5 GiB (80,8%)`; Firestore estimasi dokumen `279,02 MiB`, RAM puncak `2,48 GiB / 3,5 GiB (70,9%)`.
- **Verifikasi Kebenaran Lintas DB:** `5.000/5.000` *point lookups*, `20.000` dokumen *filter query*, dan total `484.816` pada 50 kueri `COUNT` identik 100% di keenam run.

> *Catatan Kritis*: Perbedaan karakteristik antara emulator lokal dan arsitektur *managed cloud* produksi di literatur (Bell et al., 2026; Elhemali et al., 2022) dibahas mendalam pada Laporan dan Paper JICSA.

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

# Benchmark v1 100.000 record, terisolasi. --no-deps mencegah Compose menyalakan database pesaing:
docker compose stop firestore-emulator && docker compose up -d dynamodb-local
docker compose --profile bench run --rm --no-deps benchmark-runner python scripts/benchmark_dynamodb.py --runs 3
docker compose stop dynamodb-local && docker compose up -d firestore-emulator
docker compose --profile bench run --rm --no-deps benchmark-runner python scripts/benchmark_firestore.py --runs 3
docker compose --profile bench run --rm --no-deps benchmark-runner python scripts/analyze_results.py
```

> `scripts/run_all.py` tetap bisa dipakai untuk uji cepat, tetapi kedua container menyala bersamaan.

#### Benchmark v2 (perbandingan setara, 5 blok)
Setiap varian dijalankan pada container baru, dengan pemanasan sebelum pengukuran dan urutan yang dibalik pada blok genap. Di PowerShell:
```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_v2.ps1 -Smoke   # uji cepat 1.000 record
powershell -ExecutionPolicy Bypass -File .\scripts\run_v2.ps1          # resmi, 5 blok
```

| Varian | Konfigurasi | Yang diuji |
| :--- | :--- | :--- |
| `ddb_all` | GSI `ALL`, batch 25 | lima operasi |
| `ddb_keys` | GSI `KEYS_ONLY`, batch 25 | bulk insert, COUNT |
| `ddb_nogsi` | tanpa GSI, batch 25 | bulk insert |
| `fs_400` | batch 400 | lima operasi |
| `fs_25` | batch 25 | bulk insert |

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

   End
