# Kuis Pintar

Aplikasi latihan pengetahuan umum dengan tutor AI.
Proyek Besar Praktikum Algoritma dan Struktur Data, Kelompok KOCAK,
Fakultas Teknologi Informasi, Universitas Kristen Duta Wacana.

| Anggota | NIM |
|---|---|
| Brillyan Herlambang Anugerah Seleng | 71251202 |
| Raffiel Gideon Nyolo Nyolo | 71251214 |
| Elgin Brav Ekazatia | 71251234 |

## Tentang aplikasi

Latihan pengetahuan umum sering tidak terarah: soal tidak dijelaskan, bidang yang lemah
tidak ketahuan. Kuis Pintar membantu pengguna:

- memilih kategori, tingkat kesulitan, dan jumlah soal, lalu mengerjakan soal satu per satu;
- melihat akurasi per kategori dan progres antar-sesi dalam grafik;
- mendapat penjelasan dari Gemini untuk soal yang dijawab salah;
- mengunduh laporan (Excel/JSON) dan mengunggah riwayat JSON untuk melanjutkan progres;
- (tambahan) berlatih dalam mode tantangan waktu: batas waktu per soal dan bonus poin untuk jawaban cepat.

> Status: semua fitur wajib (1-10) dan fitur tambahan (11) sudah jadi. Sudah jadi:
> - fitur 1 (pengaturan kuis)
> - fitur 2 (pengambilan soal dari API)
> - fitur 3 (mengerjakan kuis dari antrean)
> - fitur 4 (anti soal berulang dengan set)
> - fitur 5 (statistik per kategori/kesulitan dengan Counter, peringkat dengan merge sort)
> - fitur 6 (riwayat sesi dengan stack undo/redo, pencarian soal dengan linear search, urutan sesi dengan merge sort)
> - fitur 7 (cache hash table untuk data API dengan statistik hit/miss)
> - fitur 8 (grafik batang, donut, dan garis dengan Altair)
> - fitur 9 (tutor AI Gemini untuk soal yang salah, jawabannya disimpan di cache)
> - fitur 10 (ekspor Excel/JSON dan unggah riwayat JSON untuk melanjutkan progres)
> - fitur 11, tambahan (mode tantangan waktu: batas waktu per soal dan bonus skor untuk jawaban cepat)
>
> Baru di tahap ini (fitur 11): saklar "Mode tantangan waktu" di tab Mulai Kuis. Lihat bagian di bawah.

## Fitur tambahan: mode tantangan waktu

Aktifkan saklar **⏱ Mode tantangan waktu** di tab Mulai Kuis, lalu pilih batas waktu per soal
(10, 15, 20, 30, 45, atau 60 detik; bawaan 20).

- Di tab Kerjakan Soal, tekan **Mulai tantangan**. Hitung mundur baru berjalan setelah tombol ini
  ditekan, jadi waktu soal pertama tidak terpakai selama masih di tab Mulai Kuis.
- Bar hitung mundur diperbarui setiap detik (`st.fragment(run_every=1)`) tanpa memuat ulang halaman.
- Jawaban benar = 10 poin + bonus kecepatan 0-10. Bonus sebanding dengan sisa waktu:
  `bonus = 10 x sisa_waktu / batas_waktu`, dibulatkan. Contoh, batas 20 detik dan dijawab dalam 4 detik:
  10 + 8 = 18 poin.
- Jawaban salah = 0 poin. Waktu habis = soal dicatat **dilewati** (0 poin), jawaban benar ditampilkan,
  dan soal tidak masuk antrean lagi. Soal yang sengaja dilewati tetap masuk ke belakang antrean,
  dan waktunya dihitung ulang saat soal itu muncul lagi.
- Skor biasa (jumlah benar) dan statistik tetap sama seperti mode biasa. Poin tantangan ditampilkan
  di sidebar, di akhir kuis, dan di tab Hasil (poin, bonus, rata-rata waktu jawab, jumlah habis waktu).
- Riwayat sesi punya kolom Poin dan urutan "Poin tantangan tertinggi" (merge sort).
- Ekspor Excel mendapat kolom Waktu jawab, Bonus, dan Poin jika ada sesi tantangan. File JSON ikut
  menyimpan poin, jadi tetap terbaca setelah diunggah lagi. File JSON lama (tanpa poin) tetap bisa diunggah.

## Sumber data

Soal diambil dari [Open Trivia Database](https://opentdb.com/api_config.php)
(gratis, tanpa API key, lisensi CC BY-SA 4.0). Soal berbahasa Inggris.

| Endpoint | Dipakai untuk |
|---|---|
| `GET /api_category.php` | Daftar 24 kategori soal |
| `GET /api_count.php?category={id}` | Jumlah soal tersedia per kategori dan kesulitan |
| `GET /api_token.php?command=request` | Token sesi agar soal tidak berulang |
| `GET /api.php?amount=..&category=..&difficulty=..&type=..&token=..` | Mengambil soal (maksimal 50 per permintaan) |

Batas pemakaian: satu permintaan per 5 detik per alamat IP.

## Teknologi

Python, Streamlit, Pandas, Requests, Altair, OpenPyXL, Google GenAI SDK (Gemini), Pytest.

## Struktur data dan algoritma

| Kebutuhan | Struktur data / algoritma |
|---|---|
| Menyimpan soal dari API | List dan dictionary |
| Menyajikan soal satu per satu | Queue (`collections.deque`) |
| Mencegah soal berulang | Set |
| Cache API dan jawaban AI | Dictionary (hash table) |
| Riwayat sesi (undo/redo) | Stack |
| Statistik per kategori | Counter |
| Mengacak pilihan jawaban | Fisher-Yates shuffle |
| Peringkat kategori dan sesi | Merge sort |
| Mencari soal di riwayat | Linear search |

## Cara menjalankan

```
git clone https://github.com/elginbrav123170/kuis-pintar.git
cd kuis-pintar
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # Mac/Linux
pip install -r requirements.txt
streamlit run app.py
```

API key Gemini: salin `.streamlit/secrets.toml.example` menjadi `.streamlit/secrets.toml`,
lalu isi key-nya. File `secrets.toml` tidak ikut di-commit.

Cache disimpan sebagai file JSON di folder `cache/` (`cache/api.json` untuk data Open Trivia DB, berlaku 1 jam, `cache/ai.json` untuk penjelasan Gemini) dan dimuat lagi saat aplikasi dijalankan ulang. Folder ini dibuat otomatis dan sudah masuk `.gitignore`, jadi tidak ikut di-commit atau di-push.

Menjalankan tes:

```
pytest
```

## Pembagian file

| File | Pemilik |
|---|---|
| `app.py`, `data.py`, `ui_kuis.py` | Brilly |
| `cache.py`, `antrean.py`, `history.py`, `statistik.py`, `sorting.py`, `search.py`, `tantangan.py`, `tests/` | Raffiel |
| `charts.py`, `export.py`, `ai_tutor.py`, `ui_hasil.py`, `ui_tutor.py`, `ui_ekspor.py`, `data_contoh.py` | Elgin |

## Alur kerja Git

Tidak ada yang push langsung ke `main`. Setiap fitur dikerjakan di branch
`nama/fitur` (misalnya `raffiel/antrean-soal`), lalu digabung lewat pull request
yang di-review minimal satu anggota lain.
