# Kajian Literatur & Profil Teknis Mendalam (Dimensi 1–7)
## Firebase Firestore vs. Amazon DynamoDB untuk Kebutuhan Sistem AI

**Kelompok:** 22 — 12S3102 Basis Data Lanjut (Institut Teknologi Del)  
**Penanggung Jawab Firebase Firestore:** Choqy Pananda Sirait (`12S24012`)  
**Penanggung Jawab Amazon DynamoDB:** Immanuel Alexander Tambunan (`12S24034`)  
**Gaya Sitasi:** APA 7th Edition (24 referensi terverifikasi — [`references/all_references.ris`](../references/all_references.ris) & [`references/all_references.bib`](../references/all_references.bib))

> **Catatan Penggunaan (Integritas Akademik & Turnitin):**  
> Dokumen ini berfungsi sebagai *basis pengetahuan teknis terverifikasi* untuk Bab 3–4 Laporan Tugas (Bahasa Indonesia) dan bagian *Related Work* + *Architectural Comparison* Paper JICSA (Bahasa Inggris). Saat memindahkan ke naskah final MS Word, kedua anggota wajib menelaah ulang, menyusun kalimat dengan gaya penulisan akademik masing-masing, serta menyisipkan sitasi secara otomatis melalui **Mendeley Cite** dari file `all_references.ris`.

---

## 1. Profil Lengkap Firebase Firestore (Dimensi 1–7)
*Penanggung Jawab Utama: Choqy Pananda Sirait (`12S24012`)*

### Dimensi 1 — Tujuan dan Latar Belakang
**Firebase Firestore** (secara resmi disebut *Cloud Firestore*) adalah basis data dokumen NoSQL *fully managed* dan *serverless* yang dikembangkan oleh Google Cloud dan dirilis secara umum pada tahun 2019 sebagai penerus generasi baru dari *Firebase Realtime Database* (RTDB) sekaligus *Google Cloud Datastore*. Firestore dirancang untuk mengatasi keterbatasan RTDB—yakni struktur pohon JSON tunggal yang sulit di-query secara kompleks dan keterbatasan skalabilitas lintas wilayah—sambil mempertahankan keunggulan sinkronisasi klien *real-time* dan dukungan *offline-first* bagi aplikasi web, seluler, dan *backend* modern (Bell et al., 2026; Kot & Smołka, 2023).

### Dimensi 2 — Model Data
Firestore mengadopsi **model dokumen hierarkis (*hierarchical document store*)** yang tersusun atas **Collections → Documents → Subcollections**. Setiap dokumen merupakan objek key-value mirip JSON yang bersifat *schema-less / schema-flexible*, sehingga dua dokumen dalam koleksi yang sama dapat memiliki struktur atribut berbeda tanpa migrasi skema (Khan et al., 2023).
- **Tipe Data:** String, Integer (64-bit), Double (64-bit), Boolean, Timestamp, GeoPoint, Reference, Null, Bytes (blob biner), Array, Map bersarang (*nested maps*), serta tipe khusus **`VectorValue`** (hingga **2.048 dimensi** pada Cloud Firestore untuk penyimpanan *embedding* AI).
- **Batasan Penting:** Ukuran maksimum satu dokumen adalah **1 MiB**, kedalaman *subcollection* hingga 100 tingkat, dan *array* dapat diindeks menggunakan operator `array-contains` / `array-contains-any`.

### Dimensi 3 — Struktur Penyimpanan dan Arsitektur
Secara internal, Cloud Firestore dibangun di atas fondasi infrastruktur penyimpanan terdistribusi Google (**Cloud Spanner / Colossus**) yang dipadukan dengan lapisan mesin *real-time query matching* dan *change streams* terdistribusi (*live database engine*), dikelola secara otomatis oleh sistem penyeimbang beban internal seperti **Autopilot** dan **Slicer** (Bell et al., 2026; Dong et al., 2024).
- **Struktur Penyimpanan & Partisi:** Data dokumen dan entri indeks disimpan dalam format terurut secara leksikografis pada *tablet / range partitions* (*log-structured / LSM-backed distributed storage* pada lapisan penyimpanan Google). Karena partisi berbasis rentang kunci terurut, penggunaan ID dokumen yang monoton/sekuensial (mis. *timestamp* atau *auto-increment*) dapat memicu ***hotspotting*** pada satu *tablet*; praktik terbaik mengharuskan ID terdistribusi acak seperti UUID atau *hash*.
- **Replikasi & Properti Performa Query:** Replikasi sinkron dilakukan lintas zona/wilayah melalui protokol konsensus **Paxos** (dipadukan dengan *TrueTime* untuk urutan transaksi global). Keunikan arsitektural Firestore adalah jaminan bahwa **waktu eksekusi query sebanding dengan ukuran *result set*** (karena seluruh query wajib didukung indeks), bukan ukuran total koleksi.

### Dimensi 4 — Bahasa Query dan API
Firestore tidak menggunakan SQL, melainkan menyediakan **fluent API** melalui SDK resmi berbasis **gRPC** (untuk server SDK seperti Python, Node.js, Java, Go) dan **WebChannel/REST** (untuk klien Web/Mobile/Flutter).
- **Kemampuan Query & Indeks:** Mendukung filter kesetaraan (`==`), rentang (`<, <=, >, >=`), `in`, `array-contains`, pengurutan (`orderBy`), paginasi kursor (`startAfter`), serta **real-time snapshot listeners** (`onSnapshot`) yang mendorong perubahan dokumen secara langsung ke klien (Bell et al., 2026). Firestore secara otomatis membuat *single-field index* untuk setiap atribut (dapat dikecualikan untuk hemat ruang/biaya pada field besar seperti *blob* atau vektor), serta mewajibkan *composite index* untuk filter multi-atribut.
- **Agregasi & Pencarian Vektor:** Mendukung agregasi sisi server (`count()`, `sum()`, `avg()`) tanpa mentransfer isi dokumen ke klien—mengurangi biaya baca dan ukuran payload secara signifikan (Semma, 2023). Di lingkungan Cloud Firestore, tersedia pula pencarian kesamaan vektor KNN (`findNearest` dengan jarak *Cosine*, *Euclidean*, dan *Dot Product*).
- **Keterbatasan Query:** Tidak mendukung *join* antar-koleksi secara native, tidak memiliki pencarian *full-text* bawaan, dan memiliki aturan pembatasan pada kombinasi beberapa filter ketidaksetaraan/pengurutan.

### Dimensi 5 — Konsistensi dan Transaksi
- **Posisi CAP & PACELC:** Pada arsitektur produksinya di atas Paxos/Spanner, Firestore diklasifikasikan sebagai sistem **CP** (memprioritaskan *Consistency* dan *Partition Tolerance*) dan **PC/EC** pada kerangka PACELC (Ahmed et al., 2023; Bell et al., 2026).
- **Model Konsistensi:** Menjamin **Strong Consistency (External Consistency / Linearizability)** secara *default* pada pembacaan dokumen maupun query—bahkan pada konfigurasi *multi-region*. Pada sisi klien Web/Mobile, SDK menyediakan *local persistence cache* untuk operasi *offline* yang kemudian disinkronkan secara *eventual* ketika jaringan pulih.
- **Dukungan ACID:** Mendukung transaksi **ACID** multi-dokumen (maksimal 500 dokumen/operasi per transaksi atau *WriteBatch*), menggunakan *optimistic concurrency control* pada SDK klien mobile/web dan *pessimistic locking* pada SDK server.

### Dimensi 6 — Skalabilitas dan Ketersediaan
- **Skalabilitas:** Sepenuhnya *serverless* dan elastis secara horizontal tanpa konfigurasi *shard* manual (Li et al., 2022; Mullapudi, 2025). Meski demikian, Firestore menerapkan aturan *ramp-up* bertahap (**500/50/5 rule**: mulai dari 500 operasi/detik dan naik maksimal 50% setiap 5 menit) agar *auto-splitter* partisi dapat menyesuaikan beban tanpa memicu *throttling* atau *load shedding* (Bell et al., 2026). Penulisan berkelanjutan ke **satu dokumen tunggal yang sama** dibatasi sekitar 1 tulis/detik guna mencegah kontensi kunci.
- **Ketersediaan & Pemulihan:** Menyediakan SLA **99,999%** untuk *multi-region* dan **99,99%** untuk *regional*, toleransi kegagalan zona otomatis, *Point-in-Time Recovery (PITR)*, ekspor/impor terkelola, serta kebijakan TTL (*Time-to-Live*) untuk penghapusan dokumen otomatis.

### Dimensi 7 — Ekosistem dan Operasional
- **Lisensi & Operasional:** Layanan *proprietary fully managed* di Google Cloud Platform (GCP) dengan tingkat *vendor lock-in* tinggi; pengembangan lokal dibantu oleh **Firebase Emulator Suite**.
- **Integrasi AI & Python:** Memiliki SDK Python resmi (`google-cloud-firestore`), integrasi erat dengan **Vertex AI**, **Firebase Genkit**, **Cloud Functions**, serta konektor resmi **LangChain** (`FirestoreVectorStore`, `FirestoreChatMessageHistory`) untuk pengembangan aplikasi RAG dan *chatbot*.
- **Model Biaya:** Berbasis *pay-as-you-go* per jumlah **document reads, writes, dan deletes**, ditambah biaya penyimpanan (GB/bulan) dan *network egress*. Penelitian Semma (2023) menekankan bahwa desain struktur dokumen yang kurang optimal dapat menyebabkan lonjakan jumlah *document reads* dan biaya operasional, sehingga optimasi agregasi sisi server atau denormalisasi terkendali sangat krusial.

---

## 2. Profil Lengkap Amazon DynamoDB (Dimensi 1–7)
*Penanggung Jawab Utama: Immanuel Alexander Tambunan (`12S24034`)*

### Dimensi 1 — Tujuan dan Latar Belakang
**Amazon DynamoDB** adalah basis data NoSQL *fully managed serverless* berorientasi *key-value* dan dokumen yang diluncurkan oleh Amazon Web Services (AWS) pada tahun 2012. Lahir dari pelajaran operasional sistem *e-commerce* Amazon dan evolusi makalah *Dynamo* (2007), DynamoDB dirancang khusus untuk memberikan **latensi *single-digit millisecond* yang sangat dapat diprediksi pada skala ekstrem apa pun**—terbukti menangani puncak beban hingga **89,2 juta permintaan per detik** selama Amazon Prime Day dengan ketersediaan tinggi dan tanpa manajemen infrastruktur manual (Elhemali et al., 2022).

### Dimensi 2 — Model Data
DynamoDB mengadopsi **model *Key-Value* & *Document Hybrid*** yang diorganisasi ke dalam **Tables → Items → Attributes**.
- **Penanganan Skema:** Bersifat *schema-less* untuk atribut non-kunci, tetapi mewajibkan deklarasi **Primary Key** saat pembuatan tabel: berupa *Simple Primary Key* (**Partition Key / PK** saja) atau *Composite Primary Key* (**Partition Key + Sort Key / SK**). Desain skema di DynamoDB sangat berorientasi pada pola akses (*access-pattern-driven / single-table design*).
- **Tipe Data:** Tipe skalar (`S` String, `N` Number, `B` Binary—ideal untuk vektor *embedding* `float32` terkompresi biner), tipe himpunan (`SS`, `NS`, `BS`), serta tipe dokumen bersarang (`L` List, `M` Map).
- **Batasan Penting:** Ukuran maksimum satu item dibatasi secara ketat pada **400 KB** (termasuk nama dan nilai seluruh atribut), sehingga payload sangat besar (mis. gambar atau dokumen mentah ber-megabyte) umumnya disimpan di Amazon S3 dengan pointer URL di DynamoDB.

### Dimensi 3 — Struktur Penyimpanan dan Arsitektur
Arsitektur internal DynamoDB memisahkan lapisan komputasi perutean dari lapisan penyimpanan terdistribusi (*compute-storage disaggregation*) (Dong et al., 2024; Elhemali et al., 2022):
- **Komponen Utama:** *Stateless Request Routers* (menerima permintaan HTTPS, mengautentikasi IAM, merutekan ke partisi melalui *Metadata/Partition Cache*), *Auto-Admin* (pengelola kesehatan node, partisi, dan *split*), serta *Storage Nodes*.
- **Struktur Penyimpanan Internal:** Setiap *Storage Node* menyimpan data item dalam struktur **B-tree** di atas SSD lokal yang dipadukan dengan *write-ahead replication log* untuk durabilitas (Elhemali et al., 2022).
- **Partisi & Replikasi:** Tabel dipartisi secara horizontal menggunakan *consistent hashing* terhadap nilai **Partition Key** (dan diurutkan berdasarkan **Sort Key** di dalam partisi). Setiap partisi direplikasi secara 3-arah (*3-way replication*) melintasi tiga *Availability Zones (AZ)* menggunakan konsensus **Paxos** dengan mekanisme *leader election*. Untuk mencegah *hot partitions*, DynamoDB menerapkan **Adaptive Capacity**, *global admission control* (GAC), serta pemecahan partisi dinamis (*split-for-heat*) berdasarkan suhu trafik maupun ukuran (>10 GB).

### Dimensi 4 — Bahasa Query dan API
DynamoDB diakses melalui **REST/JSON over HTTPS** lewat AWS SDK (seperti `boto3` di Python, AWS SDK for JS/Java/Go) dan juga mendukung **PartiQL** (bahasa query kompatibel-SQL untuk operasi CRUD sederhana).
- **Operasi & Pola Akses:** Operasi inti mencakup `GetItem`, `PutItem`, `UpdateItem` (mendukung *atomic counters* & ekspresi parsial), `DeleteItem`, `BatchGetItem` (maks. 100 item), `BatchWriteItem` (maks. 25 item), `Query` (wajib menyertakan kesetaraan `PK`, opsional rentang pada `SK`), serta `Scan` (pemindaian penuh tabel yang mahal dan dihindari pada produksi).
- **Indeks Sekunder:** Mendukung **Local Secondary Index (LSI)** (maks. 5, berbagi `PK` dengan `SK` berbeda, dibuat saat kreasi tabel, mendukung *strong consistency*) dan **Global Secondary Index (GSI)** (default maks. 20, `PK`/`SK` bebas, bersifat *eventually consistent*).
- **Keterbatasan Query:** Tidak mendukung *join*, tidak memiliki fungsi agregasi analitik native (`SUM`, `AVG`, `GROUP BY`—operasi `Select="COUNT"` tetap memindai entri indeks/tabel per halaman 1 MB), dan **tidak memiliki dukungan native *vector similarity search***.

### Dimensi 5 — Konsistensi dan Transaksi
- **Posisi CAP & PACELC:** Bersifat **Tunable Consistency** per permintaan baca! Pada mode *default* (**Eventually Consistent Read**), DynamoDB beroperasi seperti **PC/EL** (mengutamakan latensi sangat rendah dengan membaca dari replika mana pun dengan biaya 0,5 RCU). Pengguna dapat meminta **Strongly Consistent Read** (**PC/EC**, biaya 1 RCU) per operasi `GetItem`/`Query` yang diarahkan langsung ke *Paxos leader* (Elhemali et al., 2022; Ferreira et al., 2025).
- **Dukungan ACID:** Mendukung transaksi **ACID** lintas-item dan lintas-tabel (`TransactWriteItems` / `TransactGetItems`, hingga **100 item** atau **4 MB** per transaksi) melalui protokol *two-phase commit* dengan *timestamp ordering* yang dirancang tanpa *global lock manager* agar tetap skalabel pada ribuan transaksi per detik (Idziorek et al., 2023).
- **Multi-Region:** *DynamoDB Global Tables* menyediakan replikasi *active-active* lintas wilayah (umumnya *eventually consistent*, dengan opsi *Multi-Region Strong Consistency* [MRSC] pada wilayah yang didukung).

### Dimensi 6 — Skalabilitas dan Ketersediaan
- **Skalabilitas:** *Fully serverless horizontal scaling* dengan dua mode kapasitas: **On-Demand** (skala instan *pay-per-request* untuk trafik AI yang fluktuatif/tak terduga) dan **Provisioned** + *Auto Scaling* (lebih hemat untuk trafik stabil). Untuk kebutuhan latensi mikrodetik pada beban baca ekstrem, tersedia lapisan *in-memory cache* terkelola **DynamoDB Accelerator (DAX)**.
- **Ketersediaan & Pemulihan:** SLA **99,99%** untuk tabel regional dan **99,999%** untuk *Global Tables*; mampu bertahan dari kegagalan 1 AZ penuh tanpa kehilangan data atau *downtime*. Mendukung *Point-in-Time Recovery (PITR)* hingga 35 hari, *on-demand backup*, *change data capture* melalui **DynamoDB Streams**, serta penghapusan item otomatis tanpa biaya tulis melalui fitur **Time-to-Live (TTL)**.

### Dimensi 7 — Ekosistem dan Operasional
- **Lisensi & Operasional:** Layanan *proprietary fully managed* di ekosistem AWS (*vendor lock-in* tinggi); pengujian lokal difasilitasi melalui image resmi **`amazon/dynamodb-local`** (berbasis Java/SQLite).
- **Integrasi AI & Python:** Didukung penuh oleh **`boto3`** (Python), terintegrasi native dengan **AWS Lambda** (via DynamoDB Streams), **Amazon SageMaker** (sebagai penyimpanan *online feature store* & *metadata*), **Amazon Bedrock**, serta **LangChain** (`DynamoDBChatMessageHistory`, *checkpointing* agen LangGraph).
- **Model Biaya:** Ditagih berdasarkan **Read Capacity Units / Read Request Units (RCU/RRU)** (per blok 4 KB) dan **Write Capacity Units / Write Request Units (WCU/WRU)** (per blok 1 KB), ditambah biaya penyimpanan (GB/bulan) dan transfer data. Sangat hemat biaya untuk akses berbasis kunci (*point lookup* & *feature serving*), tetapi cepat membengkak jika aplikasi sering melakukan `Scan` atau menyimpan item besar berulang kali diperbarui.

---

## 3. Matriks Perbandingan Komprehensif (Dimensi 1–7 + Slot Dimensi 8)

Tabel ini dirancang agar 100% setara dan siap digunakan pada **Bab 4 Laporan Tugas** maupun **Tabel Komparatif Paper JICSA**:

| No | Dimensi | Firebase Firestore | Amazon DynamoDB |
| :-: | :--- | :--- | :--- |
| **1** | **Tujuan & Latar Belakang** | Google Cloud / Firebase (GA 2019); penerus RTDB & Cloud Datastore untuk aplikasi web/mobile *real-time* berskala global dengan sinkronisasi *offline-first* (Bell et al., 2026). | AWS (2012); evolusi paper *Dynamo* (2007) untuk latensi *single-digit ms* yang dapat diprediksi pada skala puluhan juta req/detik (Elhemali et al., 2022). |
| **2** | **Model Data** | **Document Store** hierarkis (*Collections → Documents → Subcollections*); *schema-flexible*; mendukung tipe `VectorValue` (≤2048 dim); maks. dokumen **1 MiB**. | **Key-Value & Document Hybrid** (*Tables → Items → Attributes*); *schema-less* non-kunci dengan wajib `PK` (+ opsional `SK`); tipe biner `B` untuk embedding; maks. item **400 KB**. |
| **3** | **Struktur Penyimpanan & Arsitektur** | Berbasis Google Spanner/Colossus + *live query matcher* (*Autopilot/Slicer*); partisi rentang leksikografis (*ordered range/LSM-backed*); replikasi sinkron Paxos + TrueTime; rentan *hotspotting* ID monoton. | *Stateless Request Routers* + *Storage Nodes* berbasis **B-tree** di SSD + *write-ahead log*; partisi *consistent hashing* (`PK`) + *Adaptive Capacity* & *split-for-heat*; replikasi 3-AZ berbasis Paxos. |
| **4** | **Bahasa Query & API** | SDK gRPC/REST (*fluent API*); *real-time listeners* (`onSnapshot`); auto single-field + composite indexes; native server-side `count()/sum()/avg()` & **KNN vector search** (`findNearest`). Tidak ada JOIN/full-text. | REST/HTTPS (AWS SDK) & **PartiQL**; `GetItem`/`Query` (wajib PK)/`Scan`; LSI (maks. 5) & GSI (maks. 20); tidak ada JOIN, agregasi analitik native, maupun vector search native. |
| **5** | **Konsistensi & Transaksi** | **CP / PC-EC**; **Strong Consistency** default (bahkan multi-region); ACID multi-dokumen (≤500 dok); *offline cache* lokal bersifat *eventual sync*. | **Tunable Consistency** (**PC/EL** default *eventual read* = 0,5 RCU; opsi **PC/EC** *strong read* = 1 RCU); ACID lintas-item/tabel via *2PC + timestamp ordering* (≤100 item / 4 MB) (Idziorek et al., 2023). |
| **6** | **Skalabilitas & Ketersediaan** | *Serverless* horizontal otomatis; *ramp-up rule* 500/50/5; batas ~1 write/s per dokumen sama; SLA **99,99%** (regional) / **99,999%** (multi-region); PITR & TTL. | *Serverless* horizontal (*On-Demand* instan atau *Provisioned*); opsional DAX cache mikrodetik; SLA **99,99%** (regional) / **99,999%** (Global Tables); PITR 35 hari, Streams, & TTL gratis. |
| **7** | **Ekosistem & Operasional** | Proprietary GCP/Firebase; Python SDK, Vertex AI, Genkit, LangChain; biaya per *doc read/write/delete* + storage + egress (sensitif terhadap *fan-out reads*; Semma, 2023). | Proprietary AWS; `boto3`, SageMaker Feature Store, Bedrock, Lambda Streams, LangChain; biaya per **RCU/WCU (4 KB / 1 KB)** + storage (efisien untuk *key-value*, mahal untuk `Scan`). |
| **8** | **Performansi (Eksperimen 100k arXiv)** | *\[Akan diisi hasil nyata 3× run Docker Emulator: throughput, wall time, mean±SD, p95/p99, RAM, ukuran payload + diskusi vs literatur cloud\]* | *\[Akan diisi hasil nyata 3× run Docker Local: throughput, wall time, mean±SD, p95/p99, RAM, ukuran SQLite disk + diskusi vs literatur cloud\]* |

---

## 4. Sintesis Literatur Tematik (24 Referensi Terverifikasi)

Agar memenuhi kriteria nilai tertinggi rubrik (*"Referensi relevan dan mutakhir, disintesis bukan sekadar diringkas satu per satu"*), ke-24 literatur terverifikasi disintesis ke dalam **4 klaster argumen utama**:

### Klaster A — Konvergensi & Divergensi Basis Data *Cloud-Native Serverless*
Penelitian terkini menunjukkan pergeseran fundamental dari manajemen klaster basis data tradisional menuju arsitektur *cloud-native* berbasis **disagregasi komputasi dan penyimpanan (*compute-storage disaggregation*)** serta elastisitas *serverless* (Dong et al., 2024; Li et al., 2022; Hassan et al., 2021). Meskipun studi mengenai *resource management* dan desain *serverless database* (Barnhart et al., 2024; Mullapudi, 2025) menekankan efisiensi biaya *pay-per-request* untuk beban kerja tidak menentu (*bursty*), membandingkan makalah rekayasa resmi Google dan AWS menyingkap **divergensi filosofis yang tajam**: Firestore memprioritaskan *live reactive synchronization* dengan konsistensi kuat lintas wilayah (Bell et al., 2026), sementara DynamoDB memprioritaskan *predictable single-digit millisecond tail latency* melalui perutean berbasis *partition key* dan pemecahan partisi adaptif (Elhemali et al., 2022).

### Klaster B — Trade-Off Konsistensi (CAP/PACELC), Transaksi ACID, & Metodologi Benchmark
Tinjauan sistematis arsitektur SQL vs. NoSQL (Khan et al., 2023) dan tinjauan teoretis konsistensi terdistribusi (Ahmed et al., 2023) menegaskan bahwa dikotomi klasik "NoSQL = *eventual consistency* tanpa ACID" tidak lagi berlaku penuh pada generasi *cloud NoSQL* modern. Baik Firestore maupun DynamoDB kini menyediakan transaksi ACID terdistribusi berskala besar (Idziorek et al., 2023; Bell et al., 2026). Namun, studi empiris berbasis YCSB oleh Ferreira et al. (2025) membuktikan bahwa menaikkan tingkat konsistensi dari *eventual* ke *strong* secara terukur menambah latensi dan mengurangi *throughput*—menjelaskan mengapa DynamoDB mempertahankan model *tunable read consistency*. Di sisi operasional dan evaluasi, studi Kim et al. (2023), Kot & Smołka (2023), serta Semma (2023) menegaskan pentingnya rancangan eksperimen yang adil, metrik *tail latency* (p95/p99), serta analisis dampak struktur dokumen terhadap biaya baca dan ukuran payload.

### Klaster C — Tuntutan Penyimpanan Data pada RAG, Pencarian Vektor, & GraphRAG
Ledakan sistem berbasis *Large Language Models (LLM)* menuntut mekanisme *Retrieval-Augmented Generation (RAG)* agar model dapat mengakses pengetahuan eksternal secara faktual dan mutakhir (Huang & Huang, 2026; Wu et al., 2026; Nandi et al., 2026). Survei komprehensif *Vector DBMS* oleh Pan, Wang, & Li (2024) menunjukkan bahwa penyimpanan *embedding* berdimensi tinggi membutuhkan *hybrid query* (kombinasi filter metadata terstruktur + pencarian *Approximate Nearest Neighbor [ANN]*). Di sini muncul perbedaan strategis: Cloud Firestore telah mengadopsi dukungan *native vector search* untuk skala kecil-menengah, sedangkan DynamoDB tetap berperan sebagai penyimpan metadata/dokumen cepat yang membutuhkan pendamping *vector store* khusus untuk skala masif. Selain itu, untuk penalaran relasional *multi-hop* seperti *GraphRAG* dan integrasi LLM–*Knowledge Graph* (Peng et al., 2026; Pan et al., 2024), baik model dokumen Firestore maupun *key-value* DynamoDB tidak optimal untuk penelusuran graf mendalam dibandingkan basis data graf native.

### Klaster D — *Feature Store Real-Time*, MLOps, & Memori Agen AI
Dalam siklus MLOps modern (Kreuzberger et al., 2023), *online feature store* dan sistem inferensi *real-time* menuntut latensi baca deterministik dalam hitungan milidetik sekaligus kesegaran fitur yang terjaga (Liu et al., 2023; Wooders et al., 2023)—domain di mana *point lookup* berbasis kunci DynamoDB unggul secara arsitektural. Sementara itu, survei terbaru tentang mekanisme memori agen berbasis LLM (Zhang et al., 2025) membedakan kebutuhan *short-term working memory* (riwayat sesi cepat dengan TTL), *long-term episodic/semantic memory*, dan sinkronisasi status antarmuka interaktif. Pemetaan silang inilah yang melahirkan **celah riset (*research gap*)** penelitian Kelompok 22: belum adanya studi komparatif berbasis eksperimen terkontrol yang mengevaluasi **Firebase Firestore vs. Amazon DynamoDB** secara seimbang pada 8 dimensi khusus beban kerja AI/RAG (100.000 dokumen ilmiah + *vector embeddings*) sekaligus merumuskan pola arsitektur *polyglot persistence* yang realistis.

---

## 5. Audit Kepatuhan Referensi Terhadap Syarat Jurnal JICSA

| Kriteria Modul / JICSA | Target Minimal | Capaian Kelompok 22 Saat Ini | Status |
| :--- | :---: | :---: | :---: |
| Jumlah total referensi | > 20 referensi | **24 referensi** | Memenuhi (120%) |
| Artikel jurnal ilmiah 5 tahun terakhir (2021–2026) | ≥ 80% | **22 / 24 (91,7%)** *(21 / 24 = 87,5% terbit 2022–2026)* | Memenuhi |
| Sumber prosiding/riset sisanya | ≤ 20% | **2 / 24 (8,3%)** *(USENIX ATC '22 & '23 resmi AWS)* | Memenuhi |
| Kelengkapan DOI / URL terverifikasi | Wajib jika tersedia | **24 / 24 (100%)** terverifikasi asli | Memenuhi |
| Format manajemen sitasi | APA 7th (Mendeley) | Tersedia `.ris` & `.bib` siap impor 1-klik | Memenuhi |

### Daftar Pustaka Lengkap (24 Referensi — Format APA 7th Edition)

1. Ahmed, J., Karpenko, A., Tarasyuk, O., Gorbenko, A., & Sheikh-Akbari, A. (2023). Consistency issue and related trade-offs in distributed replicated systems and databases: A review. *Radioelectronic and Computer Systems*, (2), 171–179. https://doi.org/10.32620/reks.2023.2.14
2. Barnhart, B., Brooker, M., Chinenkov, D., Hooper, T., Im, J., Jha, P. C., Kraska, T., Kurakula, A., Kuznetsov, A., McAlister, G., Muthukrishnan, A., Narayanan, A., Terry, D., Urgaonkar, B., & Yan, J. (2024). Resource management in Aurora Serverless. *Proceedings of the VLDB Endowment*, 17(12), 4038–4050. https://doi.org/10.14778/3685800.3685825
3. Bell, M., Gay, D., Jacobsson, P., Kesavan, R., Lal, N., Li, X., & Wu, H. (2026). The Live Database: Firestore's scalable and consistent realtime queries. *Proceedings of the VLDB Endowment*, 19(12), 4130–4142. https://doi.org/10.14778/3827998.3828021
4. Dong, H., Zhang, C., Li, G., & Zhang, H. (2024). Cloud-native databases: A survey. *IEEE Transactions on Knowledge and Data Engineering*, 36(12), 7772–7791. https://doi.org/10.1109/TKDE.2024.3397508
5. Elhemali, M., Gallagher, N., Gordon, N., Idziorek, J., Krog, R., Lazier, C., Mo, E., Mritunjai, A., Perianayagam, S., Rath, T., Sivasubramanian, S., Sorenson, J. C., III, Sosothikul, S., Terry, D., & Vig, A. (2022). Amazon DynamoDB: A scalable, predictably performant, and fully managed NoSQL database service. In *2022 USENIX Annual Technical Conference (USENIX ATC 22)* (pp. 1037–1048). USENIX Association. https://www.usenix.org/conference/atc22/presentation/elhemali
6. Ferreira, S., Mendonça, J., Nogueira, B., Tiengo, W., & Andrade, E. (2025). Benchmarking consistency levels of cloud-distributed NoSQL databases using YCSB. *IEEE Access*, 13, 63428–63438. https://doi.org/10.1109/ACCESS.2025.3558923
7. Hassan, H. B., Barakat, S. A., & Sarhan, Q. I. (2021). Survey on serverless computing. *Journal of Cloud Computing*, 10(1), 39. https://doi.org/10.1186/s13677-021-00253-7
8. Huang, Y.-Z., & Huang, J. X. (2026). A survey on retrieval-augmented text generation for large language models. *ACM Computing Surveys*, 58(12), 1–38. https://doi.org/10.1145/3805774
9. Idziorek, J., Keyes, A., Lazier, C., Perianayagam, S., Ramanathan, P., Sorenson, J. C., III, Terry, D., & Vig, A. (2023). Distributed transactions at scale in Amazon DynamoDB. In *2023 USENIX Annual Technical Conference (USENIX ATC 23)* (pp. 705–717). USENIX Association. https://www.usenix.org/conference/atc23/presentation/idziorek
10. Khan, W., Kumar, T., Zhang, C., Raj, K., Roy, A. M., & Luo, B. (2023). SQL and NoSQL database software architecture performance analysis and assessments—A systematic literature review. *Big Data and Cognitive Computing*, 7(2), 97. https://doi.org/10.3390/bdcc7020097
11. Kim, S., Hoang, Y., Yu, T. T., & Kanwar, Y. S. (2023). GeoYCSB: A benchmark framework for the performance and scalability evaluation of geospatial NoSQL databases. *Big Data Research*, 31, 100368. https://doi.org/10.1016/j.bdr.2023.100368
12. Kot, S., & Smołka, J. (2023). A performance analysis of a cloud database on mobile devices. *Journal of Computer Sciences Institute*, 29, 360–365. https://doi.org/10.35784/jcsi.3798
13. Kreuzberger, D., Kühl, N., & Hirschl, S. (2023). Machine learning operations (MLOps): Overview, definition, and architecture. *IEEE Access*, 11, 31866–31879. https://doi.org/10.1109/ACCESS.2023.3262138
14. Li, Z., Guo, L., Cheng, J., Chen, Q., He, B., & Guo, M. (2022). The serverless computing survey: A technical primer for design architecture. *ACM Computing Surveys*, 54(10s), 1–34. https://doi.org/10.1145/3508360
15. Liu, R., Park, K., Psallidas, F., Zhu, X., Mo, J., Sen, R., Interlandi, M., Karanasos, K., Tian, Y., & Camacho-Rodríguez, J. (2023). Optimizing data pipelines for machine learning in feature stores. *Proceedings of the VLDB Endowment*, 16(13), 4230–4239. https://doi.org/10.14778/3625054.3625060
16. Mullapudi, P. K. (2025). Serverless database architectures: A deep dive into design principles and performance considerations. *International Journal of Information Technology and Management Information Systems*, 16(2), 25–35. https://doi.org/10.34218/IJITMIS_16_02_003
17. Nandi, S., Shreya, M., Aatre, K., Sinha, A., & Nischitha, P. (2026). Retrieval-augmented generation (RAG): A comprehensive survey of architectures, optimization strategies, and open challenges. *Discover Artificial Intelligence*, 6, 2047. https://doi.org/10.1007/s44163-026-02859-9
18. Pan, J. J., Wang, J., & Li, G. (2024). Survey of vector database management systems. *The VLDB Journal*, 33(5), 1591–1615. https://doi.org/10.1007/s00778-024-00864-x
19. Pan, S., Luo, L., Wang, Y., Chen, C., Wang, J., & Wu, X. (2024). Unifying large language models and knowledge graphs: A roadmap. *IEEE Transactions on Knowledge and Data Engineering*, 36(7), 3580–3599. https://doi.org/10.1109/TKDE.2024.3352100
20. Peng, B., Zhu, Y., Liu, Y., Bo, X., Shi, H., Hong, C., Zhang, Y., & Tang, S. (2026). Graph retrieval-augmented generation: A survey. *ACM Transactions on Information Systems*, 44(2), 1–52. https://doi.org/10.1145/3777378
21. Semma, B. (2023). Cloud computing: Google Firebase Firestore optimization analysis. *Indonesian Journal of Electrical Engineering and Computer Science*, 29(3), 1719–1728. https://doi.org/10.11591/ijeecs.v29.i3.pp1719-1728
22. Wooders, S., Mo, X., Narang, A., Lin, K., Stoica, I., Hellerstein, J. M., Crooks, N., & Gonzalez, J. E. (2023). RALF: Accuracy-aware scheduling for feature store maintenance. *Proceedings of the VLDB Endowment*, 17(3), 563–576. https://doi.org/10.14778/3632093.3632116
23. Wu, S., Xiong, Y., Cui, Y., Wu, H., Chen, C., Yuan, Y., Huang, L., Liu, X., Kuo, T.-W., Guan, N., & Xue, C. J. (2026). Retrieval-augmented generation for natural language processing: A survey. *Artificial Intelligence Review*, 59, 192. https://doi.org/10.1007/s10462-026-11605-7
24. Zhang, Z.-Y., Dai, Q.-Y., Bo, X.-H., Ma, C., Li, R., Chen, X., Zhu, J.-M., Dong, Z.-H., & Wen, J.-R. (2025). A survey on the memory mechanism of large language model-based agents. *ACM Transactions on Information Systems*, 43(6), 1–47. https://doi.org/10.1145/3748302
