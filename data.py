"""Bagian Brilly: mengambil dan mengurai soal dari Open Trivia DB.

Dokumentasi API: https://opentdb.com/api_config.php
Tanpa API key. Batas: 1 permintaan per 5 detik per alamat IP, maksimal 50 soal per permintaan.
"""

import hashlib
import time
from urllib.parse import unquote

import requests

BASE_URL = "https://opentdb.com"
JEDA_DETIK = 5          # batas API: satu permintaan per 5 detik
MAKS_SOAL = 50          # batas API: maksimal 50 soal per permintaan
TIMEOUT = 15


KESULITAN = {"Semua": None, "Mudah": "easy", "Sedang": "medium", "Sulit": "hard"}
JENIS = {"Semua": None, "Pilihan ganda": "multiple", "Benar/Salah": "boolean"}

# Arti response_code dari api.php
PESAN_KODE = {
    1: "Soal yang tersedia tidak cukup untuk pilihan ini. Kurangi jumlah soal atau ganti kategori/kesulitan.",
    2: "Parameter permintaan tidak valid.",
    3: "Token sesi tidak ditemukan. Silakan mulai ulang kuis.",
    4: "Semua soal untuk pilihan ini sudah pernah muncul di sesi ini. Token perlu di-reset.",
    5: "Terlalu banyak permintaan. Tunggu 5 detik lalu coba lagi.",
}


class OpenTDBError(Exception):
    """Error dari Open Trivia DB, pesannya siap ditampilkan ke pengguna."""

    def __init__(self, pesan, kode=None):
        super().__init__(pesan)
        self.kode = kode


_waktu_terakhir = 0.0


def _get(path, params=None):
    """GET ke Open Trivia DB dengan jeda minimal JEDA_DETIK antarpermintaan."""
    global _waktu_terakhir
    tunggu = JEDA_DETIK - (time.monotonic() - _waktu_terakhir)
    if tunggu > 0:
        time.sleep(tunggu)
    try:
        respons = requests.get(f"{BASE_URL}/{path}", params=params, timeout=TIMEOUT)
        _waktu_terakhir = time.monotonic()
        respons.raise_for_status()
        return respons.json()
    except requests.RequestException as e:
        _waktu_terakhir = time.monotonic()
        raise OpenTDBError(f"Gagal menghubungi Open Trivia DB: {e}") from e


def ambil_kategori():
    """Daftar kategori soal: list of dict {"id": int, "nama": str}, urut nama."""
    data = _get("api_category.php")
    kategori = [{"id": k["id"], "nama": k["name"]} for k in data.get("trivia_categories", [])]
    return sorted(kategori, key=lambda k: k["nama"])


def minta_token():
    """Token sesi agar API tidak mengirim soal yang sama dua kali."""
    data = _get("api_token.php", {"command": "request"})
    if data.get("response_code") != 0:
        raise OpenTDBError("Gagal meminta token sesi.", data.get("response_code"))
    return data["token"]


def reset_token(token):
    """Mengosongkan riwayat soal pada token (dipakai saat kode 4)."""
    _get("api_token.php", {"command": "reset", "token": token})


def hitung_soal(kategori_id):
    """Jumlah soal tersedia untuk satu kategori, per tingkat kesulitan."""
    data = _get("api_count.php", {"category": kategori_id})
    c = data.get("category_question_count", {})
    return {
        "Semua": c.get("total_question_count", 0),
        "Mudah": c.get("total_easy_question_count", 0),
        "Sedang": c.get("total_medium_question_count", 0),
        "Sulit": c.get("total_hard_question_count", 0),
    }


def buat_id(teks_soal):
    """ID soal = 8 karakter hash SHA-1 dari teks soal (API tidak memberi ID)."""
    return hashlib.sha1(teks_soal.encode("utf-8")).hexdigest()[:8]


def parse_soal(item):
    """Mengubah satu soal mentah dari API (encode url3986) menjadi dictionary format tim.

    Urutan "pilihan" belum diacak; pengacakan (Fisher-Yates) dilakukan di antrean.py.
    """
    soal = unquote(item["question"])
    benar = unquote(item["correct_answer"])
    salah = [unquote(s) for s in item["incorrect_answers"]]
    return {
        "id": buat_id(soal),
        "kategori": unquote(item["category"]),
        "kesulitan": unquote(item["difficulty"]),
        "jenis": unquote(item["type"]),
        "soal": soal,
        "jawaban_benar": benar,
        "pilihan": salah + [benar],
    }


def ambil_soal(jumlah, kategori_id=None, kesulitan=None, jenis=None, token=None):
    """Mengambil soal dari API dan mengembalikan list of dict hasil parse_soal.

    kesulitan: "easy" | "medium" | "hard" | None, jenis: "multiple" | "boolean" | None.
    Melempar OpenTDBError dengan pesan berbahasa Indonesia jika gagal.
    """
    if not 1 <= jumlah <= MAKS_SOAL:
        raise OpenTDBError(f"Jumlah soal harus 1 sampai {MAKS_SOAL}.")
    params = {"amount": jumlah, "encode": "url3986"}
    if kategori_id:
        params["category"] = kategori_id
    if kesulitan:
        params["difficulty"] = kesulitan
    if jenis:
        params["type"] = jenis
    if token:
        params["token"] = token

    data = _get("api.php", params)
    kode = data.get("response_code", 2)
    if kode != 0:
        raise OpenTDBError(PESAN_KODE.get(kode, f"Kode respons tidak dikenal: {kode}"), kode)
    return [parse_soal(item) for item in data.get("results", [])]
