# Panduan Finalisasi & Pengumpulan Tanggal 23 Desember 2026
**Kelompok 22 — 12S3102 Basis Data Lanjut (Institut Teknologi Del)**  
Immanuel Alexander Tambunan (`12S24034`) & Choqy Pananda Sirait (`12S24012`)

---

## 1. Paket File Wajib Dikumpulkan ke ecourse (Paling Lambat 23 Desember 2026)

URL Pengumpulan: `https://ecourse2.del.ac.id/mod/assign/view.php?id=797963`  
Tautan Repositori GitHub *(ubah dari **Private** ke **Public** sebelum kumpul)*:  
`https://github.com/ImmanuelTambunan/nosql-ai-kel22-benchmark-firestore-dynamodb`

| No | Nama File Wajib | Lokasi Output Final | Catatan |
| :-: | :--- | :--- | :--- |
| 1 | `BDL_Kelompok22_Laporan.docx` | `d:\Semester 5\BASDATLAN\Tugar Proyek Akhir\` | A4, 12 pt, spasi 1,5, 4 SS terpotong bersih + grafik v1 & v2, 26 ref APA 7th |
| 2 | `BDL_Kelompok22_Laporan.pdf` | `d:\Semester 5\BASDATLAN\Tugar Proyek Akhir\` | Ekspor ulang dari `.docx` final sesudah Mendeley & parafrase |
| 3 | `BDL_Kelompok22_PaperJICSA.docx` | `d:\Semester 5\BASDATLAN\Tugar Proyek Akhir\` | Template resmi JICSA (`Palatino Linotype`), **wajib 10–15 halaman** |
| 4 | `BDL_Kelompok22_PaperJICSA.pdf` | `d:\Semester 5\BASDATLAN\Tugar Proyek Akhir\` | Ekspor ulang dari `.docx` final (**cek ulang halaman ≤ 15!**) |
| + | `BDL_Kelompok22_Presentasi.pptx` | `d:\Semester 5\BASDATLAN\Tugar Proyek Akhir\` | 12 slide presentasi Minggu 3 (opsional/sesuai sesi kelas) |

---

## 2. Alur Kerja & Commit Asli untuk Choqy (`ChoqySirait`)

> **Penting (Integritas GitHub):** Commit atas nama `ChoqySirait` **harus dilakukan dari akun GitHub Choqy sendiri** (bukan mengubah `git config` di laptop Immanuel).

1. **Immanuel** membuka GitHub repo → **Settings → Collaborators → Add people** → tambahkan `ChoqySirait`. Choqy menerima undangan lewat email.
2. Di **laptop Choqy**, jalankan:
   ```bash
   git clone https://github.com/ImmanuelTambunan/nosql-ai-kel22-benchmark-firestore-dynamodb.git
   cd nosql-ai-kel22-benchmark-firestore-dynamodb
   git config user.name "ChoqySirait"
   git config user.email "krisky325@gmail.com"
   git checkout -b feat/firestore-choqy
   ```
   *(Pastikan email sama persis dengan yang terdaftar di GitHub Settings → Emails milik Choqy agar avatar & kontribusi terhubung.)*
3. **Commit bertahap per tugas** (3 commit terpisah):
   - **Tugas 1** (`docs/Minggu2_Kajian_Literatur_Dimensi1_7_Kel22.md`): perbaiki fakta Firestore Enterprise Pipelines (JOIN subquery GA Apr 2026, full-text preview), penghapusan batas 500 tulis (sisa batas 10 MiB), dan koreksi rujukan `count()` dari Semma ke dokumentasi resmi Cloud Firestore.
     ```bash
     git add docs/Minggu2_Kajian_Literatur_Dimensi1_7_Kel22.md
     git commit -m "docs(firestore): update query and write-limit facts from 2026 docs"
     ```
   - **Tugas 2** (`references/all_references.bib`, `references/all_references.ris`, `references/week1_references.bib`, `references/week1_references.ris`, `docs/Minggu2_Kajian_Literatur_Dimensi1_7_Kel22.md`): perbaiki 5 penulis `Semma, A. B., Ali, M., Saerozi, M., Mansur, & Kusrini (2023)`, nama depan `Kot, Sylwester`, `Ahmed, Jaafar`, `Karpenko, Andrii`, serta tambahkan 2 rilis resmi 2026 (`Amazon Web Services, 2026` & `Chen & Nguyen, 2026`) agar konsisten 26 referensi.
     ```bash
     git add references docs/Minggu2_Kajian_Literatur_Dimensi1_7_Kel22.md
     git commit -m "fix(references): correct Semma et al. (2023) authors and sync 2026 refs"
     ```
   - **Tugas 3** *(setelah Benchmark v2 selesai & hasil `results/v2/summary/` sudah di-push ke `main`)*:
     ```bash
     git pull origin main
     # buat docs/Tinjauan_Firestore_v2.md (setengah halaman menjawab 4 pertanyaan v2)
     git add docs/Tinjauan_Firestore_v2.md
     git commit -m "docs(firestore): review v2 batch-size, storage and count results"
     git push -u origin feat/firestore-choqy
     ```
4. Buat **Pull Request** (`feat/firestore-choqy` → `main`), lalu Immanuel klik **Merge pull request** (**jangan pilih Squash**, agar 3 commit asli Choqy tetap tampil).

---

## 3. Eksekusi Benchmark v2 (±45 Menit, Resumable)

Setelah Docker Desktop berjalan:
```powershell
cd "d:\Semester 5\BASDATLAN\Tugar Proyek Akhir\nosql-ai-kel22-benchmark-firestore-dynamodb"
# 1) Uji cepat ~1 menit
.\scripts\run_v2.ps1 -Smoke

# 2) Eksekusi penuh 5 blok x 5 varian (~45 menit; jika terpotong, jalankan ulang perintah sama)
.\scripts\run_v2.ps1
```
Hasil otomatis tersimpan di `results/v2/summary/` (`ringkasan_v2.md`, `operasi.csv`, `rasio.csv`, `penyimpanan.csv`, `memori_puncak.csv`, `pemeriksaan.csv`, dan 3 grafik PNG 300 DPI). Setelah selesai, bangun ulang `.docx`/`.pdf` dan `.pptx` agar seluruh angka v2 otomatis masuk.

---

## 4. Tautkan *Live Citation* Mendeley di MS Word (±10 Menit)

Setelah Choqy memperbarui `.ris` (26 referensi: 22 jurnal = 84,6%, 2 USENIX ATC, 2 rilis resmi 2026), **impor ulang `references/all_references.ris` ke Mendeley Desktop** (hapus entri duplikat lama Semma yang hanya 1 penulis), lalu:

1. Buka `BDL_Kelompok22_PaperJICSA.docx` (dan `BDL_Kelompok22_Laporan.docx`) di Microsoft Word.
2. Pilih tab **References** → Style: **American Psychological Association 7th edition** *(jika dosen menyuruh IEEE, cukup ubah Style dropdown ke IEEE)*.
3. Ganti sitasi statis memakai **Insert Citation** — pastikan seluruh sitasi **Semma** kini tampil sebagai `Semma et al., 2023`, dan tambahkan sitasi `Amazon Web Services (2026)` serta `Chen & Nguyen (2026)`.
4. Di bagian **References / Daftar Pustaka**, hapus daftar teks statis lalu klik **Insert Bibliography**.
5. Pastikan `BDL_Kelompok22_PaperJICSA.docx` tetap **10–15 halaman** (atur ukuran daftar pustaka ~8,7–9 pt Palatino Linotype jika nyaris melampaui 15 halaman).

---

## 5. Cek Turnitin (No-Repository) & Checklist Final 23 Desember

- [ ] **Parafrase Natural Bersama:** Baca ulang Bab 1, Bab 2/Related Work, Diskusi, dan Kesimpulan; sesuaikan kalimat agar mengalir alami sesuai gaya pribadi sebelum cek plagiarisme & AI.
- [ ] **Cek Turnitin No-Repository:** Prioritaskan jalur resmi kampus (Perpustakaan IT Del / slot Turnitin draft di ecourse jika disediakan dosen). **Jangan pernah** mengunggah file ke situs cek plagiarisme acak yang menyimpan dokumen ke repository! Target: **Similarity < 15%** (JICSA) & **AI Detection < 25%**.
- [ ] **Ekspor PDF Final:** `File → Save As → PDF` dari `.docx` terbaru (periksa visual tiap halaman & pastikan Paper ≤ 15 halaman).
- [ ] **Ubah Repo GitHub menjadi `Public`:** Settings → Danger Zone → *Change repository visibility → Make public*.
- [ ] **Unggah ke ecourse sebelum tenggat 23 Desember 2026** (4 file wajib + tautan repo GitHub) & isi Peer Assessment jika tersedia.
