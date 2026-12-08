"""Tes history.py (stack undo/redo) dan sorting.urutkan_sesi (fitur 6)."""

from datetime import datetime

import pytest

import history
import sorting


def sesi(nomor, persen=50.0, hari=1):
    return {"nomor": nomor, "nama": "Budi", "waktu": f"2026-12-{hari:02d}T10:00:00",
            "pengaturan": {}, "skor": 1, "total": 2, "persen": persen, "jawaban": []}


def test_buat_sesi_menghitung_skor_dan_persen():
    jawaban = [{"status": "benar"}, {"status": "salah"}, {"status": "benar"}, {"status": "dilewati"}]
    s = history.buat_sesi(3, {"nama": "Ani", "kategori": "History"}, jawaban, 4, datetime(2026, 12, 8, 9, 30))
    assert (s["nomor"], s["nama"], s["skor"], s["total"], s["persen"]) == (3, "Ani", 2, 4, 50.0)
    assert s["waktu"] == "2026-12-08T09:30:00"
    assert s["jawaban"] == jawaban and s["jawaban"] is not jawaban


def test_stack_kosong():
    r = history.RiwayatSesi()
    assert r.puncak() is None and len(r) == 0
    assert not r.bisa_undo() and not r.bisa_redo()
    with pytest.raises(IndexError):
        r.undo()
    with pytest.raises(IndexError):
        r.redo()


def test_push_lalu_undo_redo_lifo():
    r = history.RiwayatSesi()
    for n in (1, 2, 3):
        r.push(sesi(n))
    assert r.puncak()["nomor"] == 3
    assert r.undo()["nomor"] == 2
    assert r.undo()["nomor"] == 1
    assert not r.bisa_undo()            # sesi paling bawah tetap tampil
    assert r.redo()["nomor"] == 2
    assert r.redo()["nomor"] == 3
    assert not r.bisa_redo()
    assert len(r) == 3


def test_push_baru_mengosongkan_redo():
    r = history.RiwayatSesi([sesi(1), sesi(2)])
    r.undo()
    assert r.bisa_redo()
    r.push(sesi(3))
    assert not r.bisa_redo()
    assert [s["nomor"] for s in r.semua()] == [1, 3]


def test_semua_termasuk_yang_di_undo_dan_nomor_berikutnya():
    r = history.RiwayatSesi([sesi(1), sesi(2), sesi(3)])
    r.undo()
    r.undo()
    assert [s["nomor"] for s in r.semua()] == [1, 2, 3]
    assert r.nomor_berikutnya() == 4
    assert history.RiwayatSesi().nomor_berikutnya() == 1


def test_urutkan_sesi_merge_sort():
    daftar = [sesi(1, 40.0, 1), sesi(2, 90.0, 3), sesi(3, 70.0, 2)]
    assert [s["nomor"] for s in sorting.urutkan_sesi(daftar, "Terbaru")] == [2, 3, 1]
    assert [s["nomor"] for s in sorting.urutkan_sesi(daftar, "Terlama")] == [1, 3, 2]
    assert [s["nomor"] for s in sorting.urutkan_sesi(daftar, "Skor tertinggi")] == [2, 3, 1]
    assert [s["nomor"] for s in sorting.urutkan_sesi(daftar, "Skor terendah")] == [1, 3, 2]
