# Luaran Minggu 1 — Rencana Benchmark Basis Data NoSQL untuk Kebutuhan AI

**Mata Kuliah:** 12S3102 — Basis Data Lanjut  
**Institusi:** Fakultas Informatika dan Teknik Elektro (FITE), Institut Teknologi Del  
**Kelompok:** 22  
**Tanggal Penyusunan:** 14 Desember 2026  
**Repositori GitHub:** `https://github.com/ImmanuelTambunan/nosql-ai-kel22-benchmark-firestore-dynamodb` *(Private selama pengerjaan; akan dibuka menjadi Public saat pengumpulan)*

---

## 1. Identitas Anggota & Pembagian Peran

| No | Nama Lengkap | NIM | Email | Penanggung Jawab Utama |
| :-: | :--- | :---: | :--- | :--- |
| 1 | **Immanuel Alexander Tambunan** | `12S24034` | `nuelimmanuel29@gmail.com` | **Amazon DynamoDB** (profil Dimensi 1–7, konfigurasi & skrip benchmark DynamoDB, integrasi Git) |
| 2 | **Choqy Pananda Sirait** | `12S24012` | `choqypenandasirait@gmail.com` | **Firebase Firestore** (profil Dimensi 1–7, konfigurasi & skrip benchmark Firestore, pengelolaan Mendeley) |

> **Tanggung Jawab Bersama:** Perancangan skema dataset 100.000 record, pelaksanaan & validasi eksperimen adil (3× pengulangan), sintesis literatur perbandingan 8 dimensi, analisis 5 kebutuhan pipeline AI & studi kasus, serta penyusunan akhir Laporan (Bahasa Indonesia) dan Paper JICSA (Bahasa Inggris).

---

## 2. Basis Data Terpilih & Alasan Pemilihan

Kelompok 22 memilih dua basis data NoSQL *cloud-native serverless* terkemuka dari kategori berbeda:

1. **Firebase Firestore** (*Kategori: Document Store*, dikembangkan oleh Google Cloud / Firebase)
2. **Amazon DynamoDB** (*Kategori: Key-Value & Wide-Column/Document Hybrid*, dikembangkan oleh Amazon Web Services)

### Alasan Akademis, Arsitektural, dan Relevansi dengan Sistem AI
1. **Perbandingan Dua Filosofi *Serverless NoSQL* Modern:** Kedua basis data sama-sama dirancang sebagai layanan *fully managed serverless* dengan skala otomatis tanpa manajemen klaster manual, namun memecahkan masalah inti yang berbeda secara fundamental. **Firestore** dirancang untuk aplikasi web/mobile *real-time* yang membutuhkan sinkronisasi *live queries*, konsistensi kuat lintas wilayah, serta dukungan *offline-first* (Bell et al., 2026). Sebaliknya, **DynamoDB** dirancang untuk latensi *single-digit millisecond* yang sangat dapat diprediksi pada skala jutaan permintaan per detik dengan model akses berbasis *partition key* (Elhemali et al., 2022).
2. **Kontras Model Data & Trade-Off Arsitektur:** Firestore menyimpan data sebagai koleksi dokumen hierarkis (*collections–documents–subcollections*) dengan dukungan indeks komposit dan agregasi sisi server (`count`, `sum`, `avg`), sedangkan DynamoDB mengutamakan desain *single-table / access-pattern-driven* dengan batas ukuran item 400 KB, *Global Secondary Index (GSI)*, serta transaksi terdistribusi berbasis *two-phase commit* (Idziorek et al., 2023).
3. **Relevansi Tinggi bagi Pipeline AI Modern:** Aplikasi AI saat ini (seperti *AI Agents*, *RAG*, dan sistem rekomendasi *real-time*) membutuhkan kombinasi antara penyimpanan dokumen semi-terstruktur beserta *vector embeddings*, *online feature store* berlatensi rendah, *agent short-term/long-term memory*, dan sinkronisasi antarmuka percakapan secara *real-time*. Membandingkan Firestore dan DynamoDB menghasilkan wawasan arsitektur *polyglot persistence* yang sangat praktis untuk sistem AI modern.

---

## 3. Rencana Dataset Eksperimen (≥100.000 Record Relevan AI)

### 3.1 Sumber & Spesifikasi Dataset
- **Dataset Publik:** **arXiv Scientific Papers Metadata** (`Cornell-University/arxiv`, publik melalui Kaggle / HuggingFace).
- **Ukuran Sampel Deterministik:** **100.000 record** publikasi ilmiah dari domain Ilmu Komputer & Kecerdasan Buatan (`cs.AI`, `cs.LG`, `cs.CL`, `cs.CV`, `cs.DB`, `cs.IR`, `cs.SE`, `cs.RO`, dll.) dengan *random seed* tetap (`seed=42`) agar 100% *reproducible*.
- **Pengayaan Fitur AI (*Dense Vector Embeddings*):** Setiap record diperkaya dengan vektor *embedding* **384 dimensi** (*float32*) yang dihasilkan dari gabungan `title + abstract` menggunakan model *open-source* standar RAG `sentence-transformers/all-MiniLM-L6-v2` (dijalankan secara efisien lewat `fastembed` ONNX Runtime).
- **Estimasi Ukuran Data:** ±4–6 KB per record (teks metadata ±1,5 KB + 384-dim *embedding* ±3–4 KB) → total ±450–600 MB mentah untuk 100.000 record. Ukuran ini jauh di bawah batas item DynamoDB (400 KB) maupun batas dokumen Firestore (1 MB), serta sangat realistis untuk dijalankan secara adil di Docker lokal dengan kuota 4 GB RAM per container.

### 3.2 Skema Kanonik & Pemetaan ke Kedua Basis Data

**Contoh Record Kanonik (JSON):**
```json
{
  "paper_id": "2401.01234",
  "title": "Scalable Retrieval-Augmented Generation for Scientific Discovery",
  "abstract": "We investigate low-latency document retrieval architectures...",
  "authors": ["Alice Smith", "Bob Tan"],
  "primary_category": "cs.AI",
  "categories": ["cs.AI", "cs.IR"],
  "year": 2024,
  "version_count": 2,
  "abstract_len": 1184,
  "embedding": [0.0124, -0.0531, 0.0892, "... (384 float32 values)"]
}
```

**Pemetaan Skema Adil:**

| Aspek Skema | Firebase Firestore | Amazon DynamoDB |
| :--- | :--- | :--- |
| **Container Data** | Collection `arxiv_papers` | Table `arxiv_papers` (`PAY_PER_REQUEST`) |
| **Primary Key** | Document ID = `paper_id` | Partition Key (`PK`) = `paper_id` (String) |
| **Secondary Index** | Automatic single-field index + Composite Index (`primary_category` ASC, `year` ASC) | Global Secondary Index `GSI_CategoryYear` (`PK`: `primary_category`, `SK`: `year_paper_id` = `"{year}#{paper_id}"`) |
| **Penyimpanan Embedding** | Array of 384 `double` (atau `VectorValue` di Cloud Firestore) | Binary `B` (`float32` packed 1.536 byte — praktik terbaik DynamoDB agar hemat payload & tanpa isu presisi `Decimal`) **dan/atau** List of Numbers untuk uji kesetaraan struktur |
| **Atribut Update** | `version_count`, `last_indexed_at` | `version_count`, `last_indexed_at` |

---

## 4. Desain Eksperimen Performansi (Dimensi 8) & Kontrol Keadilan

### 4.1 Lingkungan Eksekusi Terkontrol (Docker)
Semua pengujian akan dijalankan pada **satu mesin fisik yang sama** menggunakan `docker-compose.yml` dengan alokasi sumber daya **identik** untuk kedua basis data:
- **Amazon DynamoDB Local:** `amazon/dynamodb-local:2.5.3` (`cpus: 2.0`, `mem_limit: 4g`, `JAVA_TOOL_OPTIONS="-Xms512m -Xmx2048m"`, mode `-dbPath` persisten)
- **Firebase Firestore Emulator:** `eclipse-temurin:21-jre` + `firebase-tools@13.29.1` (`cpus: 2.0`, `mem_limit: 4g`, `JAVA_TOOL_OPTIONS="-Xms512m -Xmx2048m"`)
- **Benchmark Client:** Container `python:3.11-slim` menggunakan SDK resmi (`boto3` untuk DynamoDB, `google-cloud-firestore` untuk Firestore) pada jaringan Docker lokal (`benchmark-net`) yang sama.

> **Catatan Metodologis Penting:** Karena kedua layanan berbasis *cloud-proprietary*, eksperimen lokal menggunakan emulator resmi. Perbedaan perilaku emulator lokal (JVM/SQLite *single-node*) dibandingkan *cloud production cluster* terdistribusi (seperti replikasi Paxos, *auto-partitioning*, dan *network RTT* di Bell et al., 2026 dan Elhemali et al., 2022) akan dianalisis secara kritis pada bagian Diskusi.

### 4.2 Empat Operasi Wajib & Pengulangan
Setiap pengujian dijalankan sebanyak **3 kali pengulangan independen** (dengan *cold/clean state* yang dicatat) untuk melaporkan **rata-rata (*mean*)**, **simpangan baku (*standard deviation*)**, **latensi p50 / p95 / p99**, **throughput (ops/detik)**, **ukuran penyimpanan**, dan **penggunaan memori (`docker stats`)**:
1. **Insert / Bulk Load (100.000 record):** Memuat seluruh 100.000 dokumen/item menggunakan mekanisme *batch write* resmi masing-masing (Firestore `WriteBatch` maks. 500 dok/batch; DynamoDB `batch_writer` maks. 25 item/batch).
2. **Read by Key (*Point Lookup*):** 5.000 pembacaan acak berdasarkan `paper_id` (menggunakan daftar kunci acak identik pada kedua DB).
3. **Query dengan Filter & Agregasi:**
   - *Filter Query:* Mengambil dokumen dengan `primary_category == "cs.AI"` dan `year >= 2022` (memanfaatkan indeks Firestore vs `GSI_CategoryYear` pada DynamoDB).
   - *Aggregation Query:* Menghitung jumlah paper per kategori utama (`COUNT` sisi server di Firestore vs `Select='COUNT'` query pada GSI di DynamoDB).
4. **Update (Pembaruan Parsial):** 5.000 operasi pembaruan atribut (`version_count` + `last_indexed_at`) pada daftar `paper_id` identik.

---

## 5. Rencana Studi Kasus AI (Bonus)

**Studi Kasus:** ***Real-Time Collaborative AI Research Copilot* (Asisten Riset & Rekomendasi Paper Ilmiah Berbasis Multi-Agent RAG + Online Feature Store)**

Pemetaan terhadap 5 kebutuhan AI wajib:
1. **Penyimpanan Data Latih & Metadata:** Metadata semi-terstruktur arXiv (penulis, versi, kategori dinamis).
2. **Vector Search & RAG:** Evaluasi dukungan *native KNN vector search* pada Cloud Firestore vs kebutuhan integrasi eksternal pada DynamoDB (Pan et al., 2024).
3. **Feature Store & Inferensi *Real-Time*:** Penyajian fitur profil peneliti & *inference cache* berlatensi *single-digit millisecond* (Liu et al., 2023; Wooders et al., 2023; Elhemali et al., 2022).
4. **Knowledge Graph:** Evaluasi keterbatasan Firestore dan DynamoDB untuk *multi-hop citation GraphRAG* dibandingkan *native graph database* (Peng et al., 2026; Pan et al., 2024).
5. **Logging, Monitoring, & Memori Agen:** Sinkronisasi *real-time* ruang kerja kolaboratif di Firestore (Bell et al., 2026) vs *short-term session memory* & *high-throughput audit logging* dengan TTL otomatis di DynamoDB (Zhang et al., 2025).

---

## 6. Daftar Referensi Awal Terverifikasi (14 Referensi — Format APA 7th Edition)

Seluruh referensi di bawah ini telah diverifikasi judul, penulis, jurnal/prosiding, tahun, serta DOI/URL aslinya, dan telah dikemas dalam file siap impor Mendeley di [`references/week1_references.ris`](../references/week1_references.ris) dan [`references/week1_references.bib`](../references/week1_references.bib).

- **Komposisi Saat Ini:** **14 referensi** (melebihi syarat minimal 10 referensi Minggu 1; target akhir Minggu 2–3: >20 referensi).
- **Proporsi Jurnal 5 Tahun Terakhir (2021–2026):** **12 dari 14 (85,7%)** berupa artikel jurnal ilmiah *peer-reviewed* terbitan 2023–2026, dan **2 dari 14 (14,3%)** berupa prosiding konferensi sistem unggulan USENIX ATC (2022–2023).

### 6.1 Pemetaan Referensi ke Dimensi Benchmark & Kebutuhan AI

| No | Sitasi Singkat (APA 7th) | Jenis & Tahun | Fokus Utama & Dimensi Terkait |
| :-: | :--- | :---: | :--- |
| 1 | Bell et al. (2026) | Jurnal PVLDB (2026) | Arsitektur internal Firestore, *real-time queries*, konsistensi, skalabilitas (Dimensi 1–6) |
| 2 | Semma (2023) | Jurnal IJEECS (2023) | Optimasi query, ukuran respons, & efisiensi biaya Cloud Firestore (Dimensi 4, 7, 8) |
| 3 | Kot & Smołka (2023) | Jurnal JCSI (2023) | Benchmark CRUD Cloud Firestore vs Realtime DB vs SQLite (Dimensi 8) |
| 4 | Elhemali et al. (2022) | Prosiding USENIX ATC (2022) | Arsitektur inti Amazon DynamoDB, partisi, replikasi, latensi *single-digit ms* (Dimensi 1–6) |
| 5 | Idziorek et al. (2023) | Prosiding USENIX ATC (2023) | Transaksi ACID terdistribusi skala besar di Amazon DynamoDB (Dimensi 5, 6) |
| 6 | Khan et al. (2023) | Jurnal MDPI BDCC (2023) | SLR komparatif arsitektur SQL vs NoSQL, CAP, BASE, skalabilitas (Dimensi 2, 3, 5, 6) |
| 7 | Kim et al. (2023) | Jurnal Elsevier BDR (2023) | Metodologi benchmark NoSQL berbasis YCSB dan metrik skalabilitas (Dimensi 8) |
| 8 | Pan, Wang, & Li (2024) | Jurnal VLDB Journal (2024) | Survei komprehensif *Vector DBMS*, indeks ANN, & hybrid query untuk RAG (AI: Vector/RAG) |
| 9 | Liu et al. (2023) | Jurnal PVLDB (2023) | Optimasi pipeline data pada *ML Feature Stores* (AI: Feature Store) |
| 10 | Wooders et al. (2023) | Jurnal PVLDB (2023) | *Accuracy-aware scheduling* & latensi pemeliharaan *online feature store* (AI: Feature Store) |
| 11 | Kreuzberger et al. (2023) | Jurnal IEEE Access (2023) | Arsitektur MLOps *end-to-end*, penyimpanan metadata & monitoring (AI: Metadata & Monitoring) |
| 12 | Zhang et al. (2025) | Jurnal ACM TOIS (2025) | Survei mekanisme memori agen berbasis LLM (*short-term* & *long-term*) (AI: Agent Memory) |
| 13 | Peng et al. (2026) | Jurnal ACM TOIS (2026) | Survei komprehensif *Graph Retrieval-Augmented Generation (GraphRAG)* (AI: Knowledge Graph) |
| 14 | Pan et al. (2024) | Jurnal IEEE TKDE (2024) | Peta jalan integrasi LLM dan *Knowledge Graphs* (AI: Knowledge Graph) |

### 6.2 Daftar Pustaka Lengkap (APA 7th Edition)

1. Bell, M., Gay, D., Jacobsson, P., Kesavan, R., Lal, N., Li, X., & Wu, H. (2026). The Live Database: Firestore's scalable and consistent realtime queries. *Proceedings of the VLDB Endowment*, 19(12), 4130–4142. https://doi.org/10.14778/3827998.3828021
2. Elhemali, M., Gallagher, N., Gordon, N., Idziorek, J., Krog, R., Lazier, C., Mo, E., Mritunjai, A., Perianayagam, S., Rath, T., Sivasubramanian, S., Sorenson, J. C., III, Sosothikul, S., Terry, D., & Vig, A. (2022). Amazon DynamoDB: A scalable, predictably performant, and fully managed NoSQL database service. In *2022 USENIX Annual Technical Conference (USENIX ATC 22)* (pp. 1037–1048). USENIX Association. https://www.usenix.org/conference/atc22/presentation/elhemali
3. Idziorek, J., Keyes, A., Lazier, C., Perianayagam, S., Ramanathan, P., Sorenson, J. C., III, Terry, D., & Vig, A. (2023). Distributed transactions at scale in Amazon DynamoDB. In *2023 USENIX Annual Technical Conference (USENIX ATC 23)* (pp. 705–717). USENIX Association. https://www.usenix.org/conference/atc23/presentation/idziorek
4. Khan, W., Kumar, T., Zhang, C., Raj, K., Roy, A. M., & Luo, B. (2023). SQL and NoSQL database software architecture performance analysis and assessments—A systematic literature review. *Big Data and Cognitive Computing*, 7(2), 97. https://doi.org/10.3390/bdcc7020097
5. Kim, S., Hoang, Y., Yu, T. T., & Kanwar, Y. S. (2023). GeoYCSB: A benchmark framework for the performance and scalability evaluation of geospatial NoSQL databases. *Big Data Research*, 31, 100368. https://doi.org/10.1016/j.bdr.2023.100368
6. Kot, S., & Smołka, J. (2023). A performance analysis of a cloud database on mobile devices. *Journal of Computer Sciences Institute*, 29, 360–365. https://doi.org/10.35784/jcsi.3798
7. Kreuzberger, D., Kühl, N., & Hirschl, S. (2023). Machine learning operations (MLOps): Overview, definition, and architecture. *IEEE Access*, 11, 31866–31879. https://doi.org/10.1109/ACCESS.2023.3262138
8. Liu, R., Park, K., Psallidas, F., Zhu, X., Mo, J., Sen, R., Interlandi, M., Karanasos, K., Tian, Y., & Camacho-Rodríguez, J. (2023). Optimizing data pipelines for machine learning in feature stores. *Proceedings of the VLDB Endowment*, 16(13), 4230–4239. https://doi.org/10.14778/3625054.3625060
9. Pan, J. J., Wang, J., & Li, G. (2024). Survey of vector database management systems. *The VLDB Journal*, 33(5), 1591–1615. https://doi.org/10.1007/s00778-024-00864-x
10. Pan, S., Luo, L., Wang, Y., Chen, C., Wang, J., & Wu, X. (2024). Unifying large language models and knowledge graphs: A roadmap. *IEEE Transactions on Knowledge and Data Engineering*, 36(7), 3580–3599. https://doi.org/10.1109/TKDE.2024.3352100
11. Peng, B., Zhu, Y., Liu, Y., Bo, X., Shi, H., Hong, C., Zhang, Y., & Tang, S. (2026). Graph retrieval-augmented generation: A survey. *ACM Transactions on Information Systems*, 44(2), 1–52. https://doi.org/10.1145/3777378
12. Semma, B. (2023). Cloud computing: Google Firebase Firestore optimization analysis. *Indonesian Journal of Electrical Engineering and Computer Science*, 29(3), 1719–1728. https://doi.org/10.11591/ijeecs.v29.i3.pp1719-1728
13. Wooders, S., Mo, X., Narang, A., Lin, K., Stoica, I., Hellerstein, J. M., Crooks, N., & Gonzalez, J. E. (2023). RALF: Accuracy-aware scheduling for feature store maintenance. *Proceedings of the VLDB Endowment*, 17(3), 563–576. https://doi.org/10.14778/3632093.3632116
14. Zhang, Z.-Y., Dai, Q.-Y., Bo, X.-H., Ma, C., Li, R., Chen, X., Zhu, J.-M., Dong, Z.-H., & Wen, J.-R. (2025). A survey on the memory mechanism of large language model-based agents. *ACM Transactions on Information Systems*, 43(6), 1–47. https://doi.org/10.1145/3748302

---

## 7. Checklist Tindak Lanjut Akhir Minggu 1

- [x] Pemilihan 2 basis data & pembagian peran (Kelompok 22)
- [x] Perancangan dataset 100.000 record arXiv + 384-dim embedding & pemetaan skema
- [x] Kurasi & verifikasi 14 referensi awal + ekspor `.bib`/`.ris` untuk Mendeley
- [x] Pembuatan `docker-compose.yml`, Dockerfile Firestore Emulator & Benchmark Runner, serta `smoke_test.py`
- [ ] Instalasi Docker Desktop di laptop Immanuel & Choqy
- [ ] Inisialisasi Git & *push* awal ke repositori `ImmanuelTambunan/nosql-ai-kel22-benchmark-firestore-dynamodb` (undang Choqy sebagai *Collaborator*)
- [ ] Jalankan `docker compose up -d --build` dan `smoke_test.py` (ambil *screenshot* bukti berhasil untuk Laporan Bab 5!)
- [ ] Impor `references/week1_references.ris` ke Mendeley Reference Manager
