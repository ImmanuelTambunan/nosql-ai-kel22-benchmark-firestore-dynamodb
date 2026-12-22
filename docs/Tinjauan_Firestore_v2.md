# Tinjauan Hasil Benchmark v2 — Bagian Firebase Firestore

**Penanggung Jawab Firebase Firestore:** Choqy Pananda Sirait (`12S24012`)  
**Sumber Data:** [`results/v2/summary/ringkasan_v2.md`](../results/v2/summary/ringkasan_v2.md) (5 blok *counterbalanced* × 100.000 record arXiv + 384-dim *embedding*, container baru & pemanasan 10.000 record per varian).

1. **Pengaruh ukuran batch 25 vs. 400 pada *bulk insert* Firestore:**  
   Ya, menurunkan ukuran batch Firestore dari 400 dokumen (`fs_400`: **20,317 ± 2,271 s**; 4.968,8 ops/s) menjadi 25 dokumen (`fs_25`: **22,275 ± 1,752 s**; 4.511,0 ops/s) membuat *bulk insert* lebih lambat secara konsisten. Rasio waktu berpasangan `fs_25 / fs_400` sebesar **1,099** (lebih lambat **9,9%**) dengan interval kepercayaan 95% **`[1,055; 1,145]`**, yang **tidak memuat 1** sehingga perlambatan akibat pertambahan jumlah *round-trip* (4.000 batch vs. 250 batch) bersifat meyakinkan secara statistik.

2. **Perbandingan pada ukuran batch yang setara (25 dokumen per batch):**  
   Dengan ukuran batch yang sama-sama 25 dokumen, **Firestore Emulator (`fs_25`: 22,275 ± 1,752 s) tetap lebih cepat** dibandingkan Amazon DynamoDB Local baik saat memakai GSI ALL (`ddb_all`: **25,294 ± 2,315 s**; rasio `ddb_all / fs_25` = **1,135**, CI 95% `[1,063; 1,211]`) maupun saat **tanpa GSI sama sekali** (`ddb_nogsi`: **23,493 ± 1,836 s**; rasio `ddb_nogsi / fs_25` = **1,055**, CI 95% `[1,043; 1,066]`). Artinya, selisih awal `1,247` (`ddb_all / fs_400`) terurai tepat atas efek ukuran batch (+9,9%), biaya penulisan GSI ALL (+7,6%), dan selisih mesin lokal (+5,5%).

3. **Ukuran indeks otomatis Firestore dibanding data dokumennya:**  
   Berdasarkan rumus resmi Google Cloud Firestore (`penyimpanan.csv`), ukuran data mentah 100.000 dokumen adalah **279,0 MiB**, sedangkan pengindeksan *single-field* otomatis bawaan memakan **755,0 MiB**—yakni **2,71× ukuran datanya sendiri** sehingga total penyimpanan membengkak menjadi **1.034,0 MiB** (jauh di atas DynamoDB GSI ALL sebesar 562,8 MiB). Apabila tiga *field* berukuran besar (`embedding_f32`, `abstract`, `title`) dikecualikan dari indeks otomatis, ukuran indeks turun drastis menjadi **217,6 MiB** (`0,78×` data) dengan total **496,6 MiB** (penghematan **52,0%**).

4. **Mengapa latensi `count()` di Firestore Emulator hampir sama untuk semua kategori:**  
   Pada seluruh 13 kategori arXiv—dari yang terkecil (`cs.NE`, 658 dokumen: **1.168,0 ms**) hingga yang terbesar (`cs.LG`, 23.518 dokumen: **1.143,9 ms**)—latensi `count()` di Firestore Emulator nyaris datar di kisaran **1.093–1.185 ms**. Hal ini terjadi karena runtime lokal Firestore Emulator memindai seluruh 100.000 dokumen di koleksi secara linear ($O(N)$) tanpa mematerialisasi struktur indeks terdistribusi seperti pada layanan produksi Cloud Firestore di atas Spanner, sehingga waktu eksekusi ditentukan oleh total ukuran koleksi, bukan jumlah dokumen kategori yang cocok.

---

*Catatan pengerjaan:* Dokumen ini disusun dan ditinjau bersama pada perangkat rekan tim (Immanuel Alexander Tambunan) karena kendala kerusakan perangkat keras pada laptop pribadi Choqy Pananda Sirait, dengan sepengetahuan dosen pengampu mata kuliah.
