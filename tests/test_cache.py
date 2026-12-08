"""Tes cache.py: hash table dengan statistik hit/miss dan TTL (fitur 7)."""

import json
import os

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


# ---------- simpan ke file .json di folder cache/ ----------

def test_disimpan_ke_file_json_dan_dimuat_lagi(tmp_path):
    berkas = tmp_path / "cache" / "api.json"
    c = cache.CacheHash(berkas=str(berkas))
    c.put(("kategori",), [{"id": 9, "nama": "General Knowledge"}])
    c.put(("jumlah", 9), {"Semua": 100})
    c.put("teks", "Penjelasan **Markdown** dengan é")
    assert berkas.exists()
    isi = json.loads(berkas.read_text(encoding="utf-8"))
    assert {"kunci": ["jumlah", 9], "nilai": {"Semua": 100}, "waktu": isi[1]["waktu"]} in isi

    baru = cache.CacheHash(berkas=str(berkas))     # seperti aplikasi dijalankan ulang
    assert len(baru) == 3
    assert baru.get(("kategori",)) == [{"id": 9, "nama": "General Knowledge"}]
    assert baru.get(("jumlah", 9)) == {"Semua": 100}
    assert baru.get("teks") == "Penjelasan **Markdown** dengan é"
    assert (baru.hit, baru.miss) == (3, 0)


def test_entri_kedaluwarsa_dibuang_saat_dimuat(tmp_path):
    berkas = str(tmp_path / "api.json")
    jam = JamPalsu()
    c = cache.CacheHash(ttl_detik=3600, berkas=berkas, jam=jam)
    c.put("lama", 1)
    jam.t = 3000
    c.put("baru", 2)
    jam.t = 3700
    baru = cache.CacheHash(ttl_detik=3600, berkas=berkas, jam=jam)
    assert "lama" not in baru and baru.get("baru") == 2


def test_hapus_dan_kosongkan_ikut_tersimpan(tmp_path):
    berkas = str(tmp_path / "ai.json")
    c = cache.CacheHash(berkas=berkas)
    c.put("a", 1)
    c.put("b", 2)
    c.hapus("a")
    assert len(cache.CacheHash(berkas=berkas)) == 1
    c.kosongkan()
    assert len(cache.CacheHash(berkas=berkas)) == 0


def test_file_rusak_diabaikan(tmp_path):
    berkas = tmp_path / "api.json"
    berkas.write_text("{ ini bukan json", encoding="utf-8")
    c = cache.CacheHash(berkas=str(berkas))
    assert len(c) == 0
    c.put("a", 1)
    assert json.loads(berkas.read_text(encoding="utf-8"))[0]["kunci"] == "a"


def test_tanpa_berkas_tidak_menulis_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    cache.CacheHash().put("a", 1)
    assert list(tmp_path.iterdir()) == []


def test_path_cache_di_folder_cache():
    p = cache.path_cache("api")
    assert p.endswith(os.path.join("cache", "api.json"))
