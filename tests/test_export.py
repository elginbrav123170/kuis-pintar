"""Tes export.py: Excel dua sheet, JSON, dan impor riwayat (fitur 10)."""

import io
import json
from datetime import datetime

import pandas as pd
import pytest

import data_contoh
import export
import history


def test_tabel_soal_semua_sesi():
    sesi = data_contoh.sesi_contoh()
    df = export.tabel_soal(sesi)
    assert len(df) == 15
    assert list(df.columns) == ["Sesi", "Pemain", "Waktu", "Kategori", "Kesulitan", "Soal",
                                "Jawaban pengguna", "Jawaban benar", "Status"]
    assert list(df["Sesi"].unique()) == [1, 2, 3]


def test_tabel_ringkasan_terlemah_dulu():
    df = export.tabel_ringkasan(data_contoh.sesi_contoh())
    assert list(df.columns) == ["Kategori", "Benar", "Salah", "Dilewati", "Total", "Akurasi %"]
    assert list(df["Akurasi %"]) == sorted(df["Akurasi %"])
    assert df["Total"].sum() == 15


def test_excel_dua_sheet():
    isi = export.ke_excel(data_contoh.sesi_contoh())
    sheet = pd.read_excel(io.BytesIO(isi), sheet_name=None)
    assert list(sheet) == ["Soal", "Ringkasan Kategori"]
    assert len(sheet["Soal"]) == 15


def test_excel_riwayat_kosong_tetap_jadi():
    sheet = pd.read_excel(io.BytesIO(export.ke_excel([])), sheet_name=None)
    assert len(sheet["Soal"]) == 0


def test_json_bolak_balik():
    asli = data_contoh.sesi_contoh()
    isi = export.ke_json(asli, datetime(2026, 12, 8, 10, 0))
    meta = json.loads(isi)
    assert meta["aplikasi"] == "Kuis Pintar" and meta["diekspor"] == "2026-12-08T10:00:00"
    kembali = export.dari_json(isi)
    assert kembali == asli


def test_json_menjaga_karakter_non_ascii():
    j = {"id": "1", "kategori": "Art", "kesulitan": "easy", "soal": "Who painted “Café Terrace”?",
         "jawaban_benar": "Van Gogh", "jawaban_pengguna": "Monet", "status": "salah",
         "jenis": "multiple", "pilihan": ["Monet", "Van Gogh"]}
    s = history.buat_sesi(1, {"nama": "Ani"}, [j], 1, datetime(2026, 12, 8))
    assert "Café" in export.ke_json([s]).decode("utf-8")
    assert export.dari_json(export.ke_json([s]))[0]["jawaban"][0]["soal"] == j["soal"]


@pytest.mark.parametrize("isi, pesan", [
    (b"bukan json", "JSON"),
    (b'{"aplikasi": "Lain", "sesi": []}', "bukan riwayat"),
    (b'{"aplikasi": "Kuis Pintar", "versi": 99, "sesi": []}', "Versi"),
    (b'{"aplikasi": "Kuis Pintar", "versi": 1, "sesi": [{"nama": "x"}]}', "rusak"),
    (b'{"aplikasi": "Kuis Pintar", "versi": 1, "sesi": [{"jawaban": [{"id": "1"}]}]}', "tidak lengkap"),
])
def test_dari_json_menolak_file_salah(isi, pesan):
    with pytest.raises(ValueError, match=pesan):
        export.dari_json(isi)


def test_dari_json_menghitung_ulang_skor():
    s = data_contoh.sesi_contoh()[0]
    s["skor"], s["persen"] = 99, 99.0        # nilai palsu di file
    kembali = export.dari_json(export.ke_json([s]))[0]
    assert (kembali["skor"], kembali["persen"]) == (2, 40.0)


def test_id_soal_untuk_set():
    sesi = data_contoh.sesi_contoh()
    ids = export.id_soal(sesi)
    assert isinstance(ids, set) and len(ids) == 15
