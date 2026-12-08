"""Tes search.py: linear search soal di riwayat (fitur 6)."""

import search

JAWABAN = [
    {"kategori": "Geography", "soal": "What is the capital of Australia?", "status": "salah"},
    {"kategori": "Science: Computers", "soal": "What does CPU stand for?", "status": "benar"},
    {"kategori": "History", "soal": "In which year did World War II end?", "status": "benar"},
]


def test_cari_teks_soal_tanpa_beda_huruf_besar_kecil():
    hasil = search.cari_soal(JAWABAN, "CAPITAL")
    assert [h["kategori"] for h in hasil] == ["Geography"]


def test_cari_kategori():
    assert [h["kategori"] for h in search.cari_soal(JAWABAN, "history")] == ["History"]


def test_satu_catatan_tidak_dobel_walau_cocok_di_dua_kolom():
    data = [{"kategori": "Science", "soal": "Science question?"}]
    assert len(search.cari_soal(data, "science")) == 1


def test_kata_kunci_kosong_mengembalikan_semua_dan_tidak_ketemu_kosong():
    assert search.cari_soal(JAWABAN, "   ") == JAWABAN
    assert search.cari_soal(JAWABAN, "dinosaurus") == []


def test_cari_di_riwayat_memberi_nomor_sesi():
    riwayat = [{"nomor": 1, "jawaban": JAWABAN[:2]}, {"nomor": 2, "jawaban": JAWABAN}]
    hasil = search.cari_di_riwayat(riwayat, "what")
    assert [(h["sesi"], h["kategori"]) for h in hasil] == [
        (1, "Geography"), (1, "Science: Computers"), (2, "Geography"), (2, "Science: Computers")]
