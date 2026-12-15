# Analisis Kaitan dengan Kebutuhan Sistem AI & Studi Kasus Arsitektur Hybrid
## Pemetaan Firebase Firestore vs. Amazon DynamoDB pada Pipeline AI Modern

**Kelompok:** 22 — 12S3102 Basis Data Lanjut (Institut Teknologi Del)  
**Anggota:** Immanuel Alexander Tambunan (`12S24034` — Amazon DynamoDB) & Choqy Pananda Sirait (`12S24012` — Firebase Firestore)  
**Gaya Sitasi:** APA 7th Edition (merujuk pada 24 referensi terverifikasi di [`references/all_references.ris`](../references/all_references.ris))

> **Catatan Penggunaan (Integritas Akademik & Turnitin):**  
> Dokumen ini memuat pemetaan teknis dan argumen kritis untuk **Bab 6 Laporan Tugas** serta bagian **AI Workload Mapping & Case Study (Discussion)** pada **Paper JICSA**. Saat memindahkan ke dokumen MS Word akhir, susun ulang paragraf dengan gaya bahasa akademik tim sendiri dan tautkan seluruh sitasi melalui Mendeley Cite.

---

## 1. Pemetaan Kedua Basis Data terhadap 5 Kebutuhan Pipeline AI

Sistem kecerdasan buatan (*Artificial Intelligence*) modern tidak lagi bersifat monolitik, melainkan tersusun atas beberapa tahap *pipeline* dengan pola baca/tulis, tuntutan latensi, konsistensi, dan struktur data yang sangat berbeda (Kreuzberger et al., 2023; Dong et al., 2024). Berikut analisis kritis kesesuaian **Firebase Firestore** dan **Amazon DynamoDB** terhadap lima kebutuhan inti AI yang diwajibkan.

---

### 1.1 Penyimpanan Data Latih dan Metadata (*Training Data & Metadata Storage*)

**Tuntutan Teknis:** Menyimpan korpus teks semi-terstruktur, anotasi/label yang skemanya terus berevolusi, versi *dataset*, serta metadata eksperimen MLOps (Kreuzberger et al., 2023; Khan et al., 2023).

- **Analisis Firebase Firestore:**  
  Model dokumen hierarkis (*Collections → Documents → Subcollections*) dan sifat *schema-flexible* memudahkan penyimpanan metadata eksperimen maupun korpus teks berstruktur bersarang (seperti daftar penulis, *tag* kategori, dan riwayat versi arXiv). Batas ukuran dokumen **1 MiB** (2,5× lebih besar dari DynamoDB) memberi ruang lebih lega untuk menyimpan abstrak panjang dan anotasi bersarang. Dukungan indeks otomatis pada field tunggal, filter `array-contains`, serta agregasi sisi server (`count()`, `sum()`, `avg()`) memudahkan kurasi dan eksplorasi distribusi kelas *dataset* tanpa menarik seluruh dokumen ke klien (Semma, 2023).
- **Analisis Amazon DynamoDB:**  
  Sangat tangguh untuk menyerap (*ingest*) metadata *pipeline* berkecepatan tinggi dengan pola kunci yang terstruktur (misalnya `PK = dataset_version`, `SK = sample_id`). Namun, batas item ketat **400 KB** membatasi penyimpanan dokumen teks mentah berukuran besar (harus memindahkan isi berkas ke Amazon S3 dan menyimpan *pointer* URI di DynamoDB), serta ketiadaan agregasi analitik native menyulitkan eksplorasi statistik *dataset* secara *ad-hoc* tanpa *full scan* yang mahal (Elhemali et al., 2022).
- **Rekomendasi Beralasan:**  
  Pilih **Firebase Firestore** untuk *katalog metadata eksploratif dan korpus dokumen semi-terstruktur skala kecil–menengah* yang membutuhkan filter fleksibel dan agregasi ringan. Pilih **Amazon DynamoDB + Amazon S3** untuk *ingestion metadata pelatihan berskala besar* dengan pola akses deterministik berbasis ID pekerjaan/sampel.

---

### 1.2 Vector Search dan Retrieval-Augmented Generation (RAG)

**Tuntutan Teknis:** Menyimpan *dense vector embeddings* (mis. 384–1.536 dimensi), melakukan pencarian kemiripan semantik (*k-Nearest Neighbors* / *Approximate Nearest Neighbors* [ANN]), serta mendukung *hybrid query* yang menggabungkan filter metadata dengan pencarian vektor untuk memperkaya konteks LLM (Pan, Wang, & Li, 2024; Huang & Huang, 2026; Wu et al., 2026; Nandi et al., 2026).

- **Analisis Firebase Firestore:**  
  Di lingkungan produksi Cloud Firestore, Google menyediakan tipe data khusus **`VectorValue`** (hingga **2.048 dimensi**) beserta operasi native **`findNearest()`** yang mendukung metrik jarak *Cosine*, *Euclidean*, dan *Dot Product*, lengkap dengan *pre-filtering* metadata terindeks. Hal ini menjadikan Firestore sangat menarik untuk arsitektur RAG *single-datastore* skala kecil hingga menengah karena mengurangi kompleksitas sinkronisasi antar-database. Meski demikian, sebagaimana ditegaskan survei *Vector DBMS* oleh Pan, Wang, & Li (2024), ekstensi vektor pada basis data umum belum menyediakan penyetelan indeks ANN mendalam (seperti parameter grafik HNSW `M`/`efSearch`, *product quantization*, atau kontrol eksplisit *recall-latency trade-off*) untuk puluhan juta hingga miliaran vektor. Selain itu, pada pengujian lokal (*Firestore Emulator*), penyimpanan vektor wajib dikemas secara efisien (misalnya biner `float32` atau dikecualikan dari indeks array) guna menghindari ledakan indeks memori.
- **Analisis Amazon DynamoDB:**  
  **Tidak memiliki dukungan native untuk *vector similarity search* maupun indeks ANN.** Vektor *embedding* tetap dapat disimpan secara sangat efisien sebagai atribut biner (`B`, misalnya hanya 1.536 byte untuk vektor 384-dim `float32`) untuk pengambilan dokumen berdasarkan ID (*document hydration*) atau *re-ranking* pada himpunan kandidat kecil. Untuk pencarian semantik penuh, DynamoDB wajib dipasangkan dengan mesin vektor eksternal (seperti Qdrant, Milvus, atau Amazon OpenSearch Serverless) yang disinkronkan secara *event-driven* melalui **DynamoDB Streams + AWS Lambda**.
- **Rekomendasi Beralasan:**  
  Pilih **Firebase Firestore** untuk *MVP dan sistem RAG skala kecil–menengah* (<1 juta dokumen) yang mengutamakan kesederhanaan arsitektur *all-in-one* dan *hybrid metadata filtering*. Untuk *sistem RAG produksi berskala masif* dengan tuntutan *recall@k* dan latensi ketat, **keduanya tidak cukup berdiri sendiri**—kombinasikan dengan *dedicated Vector DBMS* (Pan, Wang, & Li, 2024).

---

### 1.3 Feature Store dan Inferensi *Real-Time*

**Tuntutan Teknis:** Menyajikan vektor fitur entitas (*user/item features*) pada saat inferensi model dengan latensi *point lookup* sangat rendah (target p99 < 10 ms), *throughput* baca sangat tinggi, skalabilitas elastis tanpa *warm-up* lama, serta menjaga kesegaran fitur (*feature freshness*) (Liu et al., 2023; Wooders et al., 2023).

- **Analisis Amazon DynamoDB:**  
  **Sangat unggul (*best-in-class*)** di antara keduanya untuk peran *Online Feature Store* dan *Inference Cache*. Arsitektur *stateless request routers* + *storage nodes* berbasis B-tree dan partisi *consistent hashing* menjamin latensi baca *single-digit millisecond* (2–5 ms) secara konsisten bahkan pada skala jutaan permintaan per detik (Elhemali et al., 2022). Ketersediaan *tunable consistency* memungkinkan layanan inferensi memilih *Eventually Consistent Read* (0,5 RCU, latensi terendah) apabila toleransi *staleness* beberapa milidetik diperbolehkan, atau *Strongly Consistent Read* untuk fitur finansial/keamanan kritis (Ferreira et al., 2025). Lebih lanjut, **DAX** mampu menekan latensi hingga tingkat mikrodetik, dan secara praktis AWS sendiri membangun *Online Store* pada **Amazon SageMaker Feature Store** menggunakan pola key-value berlatensi rendah serupa.
- **Analisis Firebase Firestore:**  
  Kurang ideal untuk *high-throughput online feature serving* berskala besar karena tiga faktor arsitektural: (1) konsistensi kuat berbasis konsensus lintas-zona secara *default* membawa *overhead* latensi lebih tinggi dibanding *eventually consistent point lookup* DynamoDB (Bell et al., 2026; Ferreira et al., 2025); (2) aturan *ramp-up* trafik **500/50/5** berisiko memicu *throttling* pada lonjakan inferensi mendadak; dan (3) batas ~1 penulisan/detik per dokumen yang sama menghambat pembaruan fitur *streaming* berfrekuensi tinggi pada entitas populer (*hot entities*).
- **Rekomendasi Beralasan:**  
  Pilih **Amazon DynamoDB** secara tegas untuk **Online Feature Store dan Inference Cache *real-time***.

---

### 1.4 Knowledge Graph (GraphRAG & Sistem Rekomendasi Relasional)

**Tuntutan Teknis:** Menyimpan entitas dan relasi berarah/berbobot serta menjalankan penelusuran graf *multi-hop* (*k-hop neighborhood traversal*, jalur terpendek, dan deteksi komunitas) untuk *GraphRAG* dan sistem rekomendasi relasional (Peng et al., 2026; Pan et al., 2024).

- **Analisis Firebase Firestore:**  
  Tidak memiliki *index-free adjacency* maupun bahasa query traversal graf native. Pemodelan graf melalui *subcollections* (`nodes/{id}/edges/{target}`) atau array `Reference` memaksa aplikasi melakukan kueri rekursif *N+1* (*fan-out reads*) pada setiap lompatan (*hop*). Semakin dalam traversal (2–3 hop), jumlah *document reads* dan biaya operasional melonjak eksponensial (Semma, 2023).
- **Analisis Amazon DynamoDB:**  
  Juga tidak memiliki mesin traversal graf native. Namun, pola desain ***Adjacency List* pada *Single-Table Design*** (`PK = NODE#id`, `SK = EDGE#rel_type#target_id`) memungkinkan pengambilan seluruh tetangga **1-hop** dalam satu operasi `Query` berlatensi milidetik dengan biaya sangat rendah. Kendati demikian, penelusuran *multi-hop* kompleks (≥3 hop) dan algoritma graf tetap harus dieksekusi secara iteratif di sisi aplikasi dengan biaya koordinasi tinggi.
- **Rekomendasi Beralasan:**  
  Untuk kebutuhan **1-hop entity-relation lookup** sederhana, **Amazon DynamoDB** (*Adjacency List pattern*) lebih efisien daripada Firestore. Namun, untuk **GraphRAG *multi-hop* dan penalaran relasional mendalam**, **baik Firestore maupun DynamoDB tidak direkomendasikan**—gunakan *native Graph Database* seperti **Neo4j** atau **Amazon Neptune** (Peng et al., 2026; Pan et al., 2024).

---

### 1.5 Logging, Monitoring, dan Memori Agen AI (*Agent Memory*)

**Tuntutan Teknis:** Agen berbasis LLM membutuhkan manajemen memori berlapis—meliputi *short-term working memory* (konteks percakapan aktif & status eksekusi *tool*), *long-term episodic/semantic memory*, sinkronisasi antarmuka percakapan secara *real-time*, serta *logging/observability* interaksi untuk evaluasi kualitas dan audit (Zhang et al., 2025; Kreuzberger et al., 2023).

- **Analisis Firebase Firestore:**  
  **Sangat unggul untuk lapisan interaksi pengguna (*collaborative chat history & live agent UI state*).** Mesin *live queries* (`onSnapshot`) mendorong perubahan status penalaran agen, respons *streaming*, dan kolaborasi banyak pengguna langsung ke aplikasi web/mobile secara *real-time* sekaligus menyimpan *cache* lokal saat klien *offline* (Bell et al., 2026; Kot & Smołka, 2023). Namun, untuk *high-volume telemetry logging* (ribuan log token/latensi per detik), biaya per *document write* dan potensi *hotspotting* pada kunci berbasis *timestamp* membuat Firestore kurang ekonomis.
- **Analisis Amazon DynamoDB:**  
  **Sangat unggul untuk *short-term session memory*, *agent execution checkpointing*, dan *high-throughput telemetry logging*.** Struktur kunci komposit (`PK = session_id`, `SK = timestamp#step_id`) sangat ideal untuk mengambil *N* giliran percakapan terakhir secara cepat (digunakan langsung oleh `DynamoDBChatMessageHistory` di LangChain & *checkpointer* LangGraph). Fitur **Time-to-Live (TTL)** menghapus memori sesi sementara atau log lama secara otomatis **tanpa biaya tulis**, sementara **DynamoDB Streams** memfasilitasi pengaliran log ke *monitoring pipeline* secara *asynchronous* tanpa menambah latensi agen (Elhemali et al., 2022).
- **Rekomendasi Beralasan:**  
  Gunakan pendekatan **komplementer**: **Firebase Firestore** untuk *live UI state* dan riwayat kolaborasi pengguna–agen, serta **Amazon DynamoDB** untuk *agent checkpoints*, *short-term session memory* ber-TTL, dan *high-throughput audit/prediction logging*.

---

## 2. Matriks Ringkas Kesesuaian untuk Kebutuhan AI

| Kebutuhan Pipeline AI | Firebase Firestore | Amazon DynamoDB | Pilihan Utama & Catatan Arsitektural |
| :--- | :---: | :---: | :--- |
| **1. Data Latih & Metadata** | ★★★★☆ (Tinggi) | ★★★☆☆ (Menengah–Tinggi) | **Firestore** (katalog metadata fleksibel & agregasi); **DynamoDB + S3** (*high-velocity ingestion*) |
| **2. Vector Search & RAG** | ★★★★☆ *(skala kecil–menengah)* | ★☆☆☆☆ *(tidak native)* | **Firestore** (RAG *all-in-one* <1M dok); **Dedicated Vector DB** (Qdrant/Milvus) untuk skala masif |
| **3. Feature Store & Inferensi *Real-Time*** | ★★☆☆☆ (Terbatas) | ★★★★★ (Sangat Tinggi) | **Amazon DynamoDB** (+ DAX bila butuh sub-ms) |
| **4. Knowledge Graph / GraphRAG** | ★☆☆☆☆ (Tidak optimal) | ★★☆☆☆ *(1-hop adjacency)* | **Native Graph DB** (Neo4j / Neptune); DynamoDB hanya untuk *1-hop lookup* |
| **5. Logging, Monitoring, & Memori Agen** | ★★★★☆ *(Live UI & Collab)* | ★★★★★ *(Checkpoints, TTL & Logs)* | **Hybrid**: Firestore (*live chat/UI*) + DynamoDB (*short-term memory, checkpoints, telemetry*) |

---

## 3. Studi Kasus Bonus: *Real-Time Collaborative AI Research Copilot*

### 3.1 Konteks & Skenario Masalah
Sebagai studi kasus realistis yang terhubung langsung dengan dataset eksperimen kami (**100.000+ publikasi ilmiah arXiv CS/AI**), kami merancang ***Real-Time Collaborative AI Research Copilot***—sebuah platform asisten riset berbasis **Multi-Agent RAG** yang digunakan oleh kelompok peneliti, dosen, dan mahasiswa untuk:
1. Mencari literatur ilmiah secara semantik sekaligus memfilter berdasarkan kategori arXiv (`cs.AI`, `cs.LG`, dll.) dan rentang tahun publikasi;
2. Berkolaborasi secara *real-time* di ruang kerja bersama (*shared literature review board*, anotasi paper, dan sesi tanya-jawab agen AI yang tersinkronisasi langsung ke web & mobile);
3. Mendapatkan rekomendasi paper personal secara *real-time* berdasarkan riwayat bacaan & minat riset tim;
4. Menelusuri jaringan sitasi lintas-paper (*multi-hop citation exploration*) untuk menemukan makalah fondasional dan celah riset.

### 3.2 Arsitektur *Polyglot Persistence* yang Direkomendasikan

Memaksakan satu basis data NoSQL tunggal untuk keempat fungsi di atas akan menimbulkan *bottleneck* performa atau pembengkakan biaya (Dong et al., 2024; Mullapudi, 2025). Oleh karena itu, kami merekomendasikan kombinasi **empat komponen penyimpanan terjustifikasi** di mana **Firebase Firestore** dan **Amazon DynamoDB** memegang peran inti yang saling melengkapi:

```mermaid
flowchart LR
    U["Web / Mobile Researchers\n(Live Collaboration & Chat)"]

    subgraph FS_LAYER ["Firebase Firestore (Google Cloud)"]
        FS1["Workspace & Live Chat\n(onSnapshot + Offline Cache)"]
        FS2["Paper Metadata Catalog &\nTeam Private Vector Search"]
    end

    subgraph ORCH ["Multi-Agent RAG & Inference API (Python / FastAPI)"]
        AG["Research Copilot Agent\n(Planner + Retriever + Synthesizer)"]
    end

    subgraph DDB_LAYER ["Amazon DynamoDB (AWS)"]
        DDB1["Online Feature Store &\nSemantic Inference Cache (<5 ms)"]
        DDB2["Agent Checkpoints & Short-Term\nSession Memory (TTL 24h)"]
        DDB3["LLM Telemetry & Audit Logs\n(TTL 30d + DynamoDB Streams)"]
    end

    subgraph SPEC ["Specialized AI Data Stores"]
        VDB["Dedicated Vector DBMS\n(Qdrant / Milvus — 100k+ arXiv HNSW)"]
        GDB["Native Graph DB\n(Neo4j — Multi-Hop Citation GraphRAG)"]
        OBJ["Object Storage\n(S3 / GCS — Full arXiv PDFs)"]
    end

    U <-->|"Real-time WebChannel/gRPC"| FS1
    U -->|"Query / Research Prompt"| AG
    AG <-->|"Metadata & Team Notes"| FS2
    AG <-->|"GetItem Features & Cache"| DDB1
    AG <-->|"Read/Write Step State"| DDB2
    AG -->|"Async Token/Latency Logs"| DDB3
    AG <-->|"Hybrid ANN Top-K Retrieval"| VDB
    AG <-->|"Multi-Hop Citation Traversal"| GDB
    AG -->|"Fetch Full PDF"| OBJ
```

### 3.3 Justifikasi Teknis Tiap Komponen Arsitektur

1. **Peran Firebase Firestore — *Real-Time Collaborative Workspace & Metadata Catalog*:**
   - **Mengapa Firestore?** Ruang kerja tim peneliti membutuhkan sinkronisasi instan (*live listeners* `onSnapshot`) ketika satu anggota menyorot kutipan atau agen AI memperbarui ringkasan literatur, termasuk kemampuan baca/anotasi saat jaringan tidak stabil (*offline persistence*) (Bell et al., 2026). Selain itu, metadata paper semi-terstruktur (daftar penulis, tag tim, catatan bersarang) serta pencarian vektor lokal untuk koleksi kecil milik satu tim dapat dilayani secara native tanpa infrastruktur tambahan.
   - **Mitigasi Risiko:** ID dokumen menggunakan `paper_id` acak/hash (bukan *timestamp* monoton) untuk mencegah *hotspotting*, dan ringkasan statistik koleksi menggunakan agregasi sisi server `count()` untuk menekan biaya *document reads* (Semma, 2023).

2. **Peran Amazon DynamoDB — *Online Feature Store, Inference Cache, Agent Memory, & Telemetry*:**
   - **Mengapa DynamoDB?** Setiap kali peneliti mengirim kueri, agen AI harus mengambil vektor preferensi pengguna (*online features*) dan memeriksa *semantic response cache* dalam waktu **<5 ms** agar tidak menambah latensi total di atas waktu inferensi LLM (Elhemali et al., 2022; Liu et al., 2023). Selain itu, eksekusi *multi-agent* menghasilkan puluhan langkah status (*checkpoints*) dan log penggunaan token berfrekuensi tinggi yang sangat cocok dengan `PK=session_id, SK=step_ts`, penghapusan otomatis gratis lewat **TTL**, serta integrasi *event-driven* ke *monitoring dashboard* lewat **DynamoDB Streams** (Zhang et al., 2025).
   - **Mitigasi Risiko:** Seluruh pola baca dirancang berbasis `GetItem` dan `Query` (nol operasi `Scan`), dengan mode *On-Demand* untuk menghadapi pola trafik riset kampus yang fluktuatif (*bursty*).

3. **Peran Basis Data Spesialis Pendamping (Menutup Celah Keduanya):**
   - **Vector DBMS Khusus (Qdrant/Milvus):** Menangani indeks HNSW berdimensi tinggi untuk ratusan ribu hingga jutaan *chunks* teks arXiv guna menjamin *recall@10* tinggi dan latensi pencarian semantik stabil (Pan, Wang, & Li, 2024; Huang & Huang, 2026).
   - **Native Graph Database (Neo4j) & Object Storage (S3/GCS):** Menangani penelusuran graf sitasi *multi-hop* (*"temukan makalah yang mensitasi karya fondasional X sekaligus relevan dengan topik Y"*) untuk *GraphRAG* (Peng et al., 2026), sementara berkas PDF penuh disimpan di *object storage* murah agar tidak melampaui batas ukuran item 400 KB (DynamoDB) maupun 1 MiB (Firestore).

### 3.4 Ringkasan Nilai Tambah Arsitektur Hybrid
Kombinasi ini membuktikan bahwa **Firebase Firestore dan Amazon DynamoDB bukanlah kompetitor yang saling meniadakan, melainkan memiliki spesialisasi komplementer dalam ekosistem AI modern**: Firestore mengoptimalkan *pengalaman kolaboratif real-time dan fleksibilitas dokumen pada sisi aplikasi*, sedangkan DynamoDB mengoptimalkan *kecepatan deterministik, manajemen state ber-TTL, dan ketahanan throughput pada sisi mesin inferensi dan MLOps*.
