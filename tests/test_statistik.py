"""Tes statistik.py (Counter) dan sorting.py (merge sort)."""

import random

import sorting
import statistik


def j(kategori, kesulitan, status):
    return {"kategori": kategori, "kesulitan": kesulitan, "status": status}


JAWABAN = [
    j("Geography", "easy", "benar"), j("Geography", "medium", "salah"),
    j("History", "hard", "benar"), j("History", "easy", "benar"),
    j("Science", "easy", "dilewati"), j("Science", "medium", "salah"),
    j("Geography", "easy", "benar"),
]


def test_hitung_status():
    c = statistik.hitung_status(JAWABAN)
    assert (c["benar"], c["salah"], c["dilewati"]) == (4, 2, 1)


def test_hitung_status_kosong_tetap_ada_kunci():
    c = statistik.hitung_status([])
    assert (c["benar"], c["salah"], c["dilewati"]) == (0, 0, 0)
    assert statistik.akurasi(c) == 0.0


def test_akurasi_dilewati_dihitung_tidak_benar():
    assert statistik.akurasi(statistik.hitung_status(JAWABAN)) == round(400 / 7, 1)


def test_statistik_per_kategori():
    hasil = {b["kategori"]: b for b in statistik.statistik_per(JAWABAN, "kategori")}
    assert hasil["Geography"] == {"kategori": "Geography", "benar": 2, "salah": 1, "dilewati": 0,
                                  "total": 3, "akurasi": 66.7}
    assert hasil["History"]["akurasi"] == 100.0
    assert hasil["Science"]["akurasi"] == 0.0


def test_statistik_per_kesulitan():
    hasil = {b["kesulitan"]: b["total"] for b in statistik.statistik_per(JAWABAN, "kesulitan")}
    assert hasil == {"easy": 4, "medium": 2, "hard": 1}


def test_merge_sort_sama_dengan_sorted():
    rng = random.Random(7)
    for n in (0, 1, 2, 5, 50):
        acak = [rng.randint(-20, 20) for _ in range(n)]
        assert sorting.merge_sort(acak) == sorted(acak)
        assert sorting.merge_sort(acak, menurun=True) == sorted(acak, reverse=True)


def test_merge_sort_tidak_mengubah_asli_dan_stabil():
    data = [("b", 1), ("a", 1), ("c", 0)]
    hasil = sorting.merge_sort(data, kunci=lambda x: x[1])
    assert hasil == [("c", 0), ("b", 1), ("a", 1)]
    assert data == [("b", 1), ("a", 1), ("c", 0)]


def test_peringkat_kategori_terlemah_dulu():
    peringkat = sorting.peringkat_kategori(statistik.statistik_per(JAWABAN, "kategori"))
    assert [b["kategori"] for b in peringkat] == ["Science", "Geography", "History"]


def test_peringkat_akurasi_sama_yang_soalnya_lebih_banyak_dulu():
    stat = [{"kategori": "A", "akurasi": 50.0, "total": 2}, {"kategori": "B", "akurasi": 50.0, "total": 4}]
    assert [b["kategori"] for b in sorting.peringkat_kategori(stat)] == ["B", "A"]
