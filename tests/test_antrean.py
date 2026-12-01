"""Tes antrean.py: queue, set anti soal berulang, dan Fisher-Yates shuffle."""

import random
from collections import Counter

import pytest

import antrean


def buat_soal(i, jenis="multiple"):
    pilihan = ["True", "False"] if jenis == "boolean" else [f"salah{i}a", f"salah{i}b", f"salah{i}c", f"benar{i}"]
    return {"id": f"id{i}", "kategori": "Geography", "kesulitan": "easy", "jenis": jenis,
            "soal": f"Soal {i}?", "jawaban_benar": pilihan[-1], "pilihan": pilihan}


# ---------- Fisher-Yates ----------

def test_fisher_yates_isi_tetap_sama_dan_asli_tidak_berubah():
    asli = [1, 2, 3, 4, 5]
    hasil = antrean.acak_fisher_yates(asli, random.Random(1))
    assert sorted(hasil) == asli
    assert asli == [1, 2, 3, 4, 5]


def test_fisher_yates_list_kosong_dan_satu_elemen():
    assert antrean.acak_fisher_yates([]) == []
    assert antrean.acak_fisher_yates(["a"]) == ["a"]


def test_fisher_yates_posisi_jawaban_benar_merata():
    rng = random.Random(42)
    posisi = Counter(antrean.acak_fisher_yates(["a", "b", "c", "BENAR"], rng).index("BENAR")
                     for _ in range(4000))
    assert set(posisi) == {0, 1, 2, 3}
    assert all(800 < n < 1200 for n in posisi.values())   # sekitar 1000 per posisi


def test_susun_pilihan_benar_salah_selalu_true_false():
    assert antrean.susun_pilihan(buat_soal(1, "boolean")) == ["True", "False"]


def test_susun_pilihan_ganda_diacak_tanpa_kehilangan_pilihan():
    s = buat_soal(1)
    assert sorted(antrean.susun_pilihan(s, random.Random(3))) == sorted(s["pilihan"])


# ---------- Set anti soal berulang ----------

def test_saring_membuang_soal_yang_sudah_terlihat():
    terlihat = {"id2"}
    baru, dibuang = antrean.saring_soal_baru([buat_soal(1), buat_soal(2), buat_soal(3)], terlihat)
    assert [s["id"] for s in baru] == ["id1", "id3"]
    assert dibuang == 1
    assert terlihat == {"id1", "id2", "id3"}


def test_saring_membuang_soal_ganda_dalam_satu_batch():
    baru, dibuang = antrean.saring_soal_baru([buat_soal(1), buat_soal(1)], set())
    assert len(baru) == 1 and dibuang == 1


def test_saring_sesi_kedua_tidak_mengulang_soal_sesi_pertama():
    terlihat = set()
    antrean.saring_soal_baru([buat_soal(1), buat_soal(2)], terlihat)
    baru, dibuang = antrean.saring_soal_baru([buat_soal(2), buat_soal(3)], terlihat)
    assert [s["id"] for s in baru] == ["id3"] and dibuang == 1


def test_saring_semua_sudah_terlihat():
    baru, dibuang = antrean.saring_soal_baru([buat_soal(1)], {"id1"})
    assert baru == [] and dibuang == 1


# ---------- Queue ----------

def test_queue_fifo():
    q = antrean.AntreanSoal([buat_soal(1), buat_soal(2), buat_soal(3)])
    assert len(q) == 3
    assert [q.dequeue()["soal"]["id"] for _ in range(3)] == ["id1", "id2", "id3"]
    assert q.kosong()


def test_dequeue_antrean_kosong():
    with pytest.raises(IndexError):
        antrean.AntreanSoal().dequeue()


def test_lewati_masuk_ke_belakang_antrean():
    q = antrean.AntreanSoal([buat_soal(1), buat_soal(2)])
    item = q.dequeue()
    assert q.lewati(item) is True
    assert [q.dequeue()["soal"]["id"] for _ in range(2)] == ["id2", "id1"]


def test_lewati_kedua_kali_jadi_final():
    q = antrean.AntreanSoal([buat_soal(1)])
    item = q.dequeue()
    q.lewati(item)
    item_lagi = q.dequeue()
    assert item_lagi["dilewati"] == 1
    assert q.lewati(item_lagi) is False
    assert q.kosong()
