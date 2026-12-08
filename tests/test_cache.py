"""Tes cache.py: hash table dengan statistik hit/miss dan TTL (fitur 7)."""

import pytest

import cache


class JamPalsu:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


def test_put_get_hit_miss():
    c = cache.CacheHash()
    assert c.get("a") is None
    c.put("a", 1)
    assert c.get("a") == 1
    assert c.get("b", "x") == "x"
    assert c.statistik() == {"isi": 1, "hit": 1, "miss": 2, "rasio_hit": 33.3}


def test_ambil_atau_hitung_hanya_memanggil_fungsi_sekali():
    c = cache.CacheHash()
    panggilan = []

    def ambil():
        panggilan.append(1)
        return ["Geography", "History"]

    for _ in range(4):
        assert c.ambil_atau_hitung(("kategori",), ambil) == ["Geography", "History"]
    assert len(panggilan) == 1
    assert (c.hit, c.miss) == (3, 1)


def test_kunci_tuple_berbeda_disimpan_terpisah():
    c = cache.CacheHash()
    c.ambil_atau_hitung(("jumlah", 9), lambda: 100)
    c.ambil_atau_hitung(("jumlah", 22), lambda: 50)
    assert c.get(("jumlah", 9)) == 100 and c.get(("jumlah", 22)) == 50
    assert len(c) == 2


def test_error_tidak_disimpan():
    c = cache.CacheHash()

    def gagal():
        raise RuntimeError("API mati")

    with pytest.raises(RuntimeError):
        c.ambil_atau_hitung("k", gagal)
    assert "k" not in c
    assert c.ambil_atau_hitung("k", lambda: 5) == 5


def test_ttl_kedaluwarsa():
    jam = JamPalsu()
    c = cache.CacheHash(ttl_detik=60, jam=jam)
    c.put("a", 1)
    jam.t = 59
    assert c.get("a") == 1
    jam.t = 61
    assert c.get("a") is None
    assert len(c) == 0


def test_hapus_dan_kosongkan():
    c = cache.CacheHash()
    c.put("a", 1)
    c.put("b", 2)
    c.hapus("a")
    c.hapus("tidak-ada")
    assert "a" not in c and "b" in c
    c.get("b")
    c.kosongkan()
    assert c.statistik() == {"isi": 0, "hit": 0, "miss": 0, "rasio_hit": 0.0}
