"""Tes ai_tutor.py (fitur 9). Gemini tidak dipanggil sungguhan: fungsi panggil diganti tiruan."""

import pytest

import ai_tutor
import cache

SALAH = {"id": "a1b2c3d4", "kategori": "Geography", "kesulitan": "easy", "jenis": "multiple",
         "soal": "What is the capital of Australia?", "pilihan": ["Sydney", "Melbourne", "Perth", "Canberra"],
         "jawaban_benar": "Canberra", "jawaban_pengguna": "Sydney", "status": "salah"}


class GeminiTiruan:
    def __init__(self, teks="**Mengapa jawaban benar** Canberra adalah ibu kota."):
        self.teks = teks
        self.prompt = []

    def __call__(self, klien, prompt, model):
        self.prompt.append((prompt, model))
        return self.teks


class ErrorAPI(Exception):
    def __init__(self, code):
        super().__init__(f"kode {code}")
        self.code = code


def test_prompt_berisi_semua_input():
    p = ai_tutor.buat_prompt(SALAH)
    for teks in ("What is the capital of Australia?", "Geography", "mudah", "Sydney, Melbourne, Perth, Canberra",
                 "Jawaban benar: Canberra", "Jawaban pengguna: Sydney", "Fakta tambahan"):
        assert teks in p


def test_jelaskan_memakai_cache_untuk_soal_yang_sama():
    c = cache.CacheHash()
    gemini = GeminiTiruan()
    teks, dari_cache = ai_tutor.jelaskan(SALAH, None, c, "model-x", panggil=gemini)
    assert teks.startswith("**Mengapa") and not dari_cache
    teks2, dari_cache2 = ai_tutor.jelaskan(SALAH, None, c, "model-x", panggil=gemini)
    assert teks2 == teks and dari_cache2
    assert len(gemini.prompt) == 1 and gemini.prompt[0][1] == "model-x"
    assert (c.hit, c.miss) == (1, 1)


def test_jawaban_salah_berbeda_untuk_soal_sama_dijelaskan_terpisah():
    c = cache.CacheHash()
    gemini = GeminiTiruan()
    ai_tutor.jelaskan(SALAH, None, c, panggil=gemini)
    ai_tutor.jelaskan({**SALAH, "jawaban_pengguna": "Perth"}, None, c, panggil=gemini)
    assert len(gemini.prompt) == 2


@pytest.mark.parametrize("status", ["benar", "dilewati"])
def test_hanya_soal_salah_yang_dijelaskan(status):
    gemini = GeminiTiruan()
    with pytest.raises(ValueError):
        ai_tutor.jelaskan({**SALAH, "status": status}, None, cache.CacheHash(), panggil=gemini)
    assert gemini.prompt == []


@pytest.mark.parametrize("kode, potongan", [(429, "Kuota"), (403, "API key"), (404, "Model"), (503, "Server")])
def test_error_gemini_jadi_pesan_jelas_dan_tidak_di_cache(kode, potongan):
    c = cache.CacheHash()

    def gagal(klien, prompt, model):
        raise ErrorAPI(kode)

    with pytest.raises(ai_tutor.TutorError, match=potongan):
        ai_tutor.jelaskan(SALAH, None, c, panggil=gagal)
    assert ai_tutor.kunci_cache(SALAH) not in c


def test_jawaban_kosong_dianggap_gagal():
    with pytest.raises(ai_tutor.TutorError):
        ai_tutor.jelaskan(SALAH, None, cache.CacheHash(), panggil=GeminiTiruan("   "))


def test_tanpa_api_key():
    with pytest.raises(ai_tutor.TutorError, match="secrets.toml"):
        ai_tutor.buat_klien("")


def test_soal_salah_menyaring_dan_tanpa_duplikat():
    benar = {**SALAH, "id": "x", "status": "benar"}
    daftar = [SALAH, benar, dict(SALAH), {**SALAH, "jawaban_pengguna": "Perth"}]
    hasil = ai_tutor.soal_salah(daftar)
    assert [h["jawaban_pengguna"] for h in hasil] == ["Sydney", "Perth"]
