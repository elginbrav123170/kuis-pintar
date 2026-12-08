"""Tes data.py tanpa internet: respons API dipalsukan."""

import pytest

import data

# Contoh soal mentah seperti dikirim api.php dengan encode=url3986
SOAL_MENTAH = {
    "type": "multiple",
    "difficulty": "medium",
    "category": "Geography",
    "question": "What%20is%20the%20capital%20of%20Australia%3F",
    "correct_answer": "Canberra",
    "incorrect_answers": ["Sydney", "Melbourne", "Perth"],
}


@pytest.fixture(autouse=True)
def tanpa_jeda(monkeypatch):
    monkeypatch.setattr(data, "JEDA_DETIK", 0)


def palsukan_get(monkeypatch, hasil):
    dipanggil = {}

    def get_palsu(path, params=None):
        dipanggil["path"] = path
        dipanggil["params"] = params
        return hasil

    monkeypatch.setattr(data, "_get", get_palsu)
    return dipanggil


def test_parse_soal_mendekode_dan_format_sesuai():
    s = data.parse_soal(SOAL_MENTAH)
    assert s["soal"] == "What is the capital of Australia?"
    assert s["jawaban_benar"] == "Canberra"
    assert set(s["pilihan"]) == {"Canberra", "Sydney", "Melbourne", "Perth"}
    assert len(s["pilihan"]) == 4
    assert s["kategori"] == "Geography"
    assert s["kesulitan"] == "medium"
    assert s["jenis"] == "multiple"
    assert len(s["id"]) == 8


def test_id_sama_untuk_soal_sama_dan_beda_untuk_soal_beda():
    assert data.buat_id("abc") == data.buat_id("abc")
    assert data.buat_id("abc") != data.buat_id("abd")


def test_parse_soal_benar_salah():
    mentah = dict(SOAL_MENTAH, type="boolean", question="The%20sky%20is%20blue.",
                  correct_answer="True", incorrect_answers=["False"])
    s = data.parse_soal(mentah)
    assert s["pilihan"] == ["False", "True"]


def test_ambil_soal_berhasil_dan_parameter_benar(monkeypatch):
    dipanggil = palsukan_get(monkeypatch, {"response_code": 0, "results": [SOAL_MENTAH]})
    hasil = data.ambil_soal(10, kategori_id=22, kesulitan="medium", jenis="multiple", token="tok")
    assert len(hasil) == 1
    assert dipanggil["path"] == "api.php"
    assert dipanggil["params"] == {"amount": 10, "encode": "url3986", "category": 22,
                                   "difficulty": "medium", "type": "multiple", "token": "tok"}


def test_ambil_soal_tanpa_filter_tidak_mengirim_parameter_kosong(monkeypatch):
    dipanggil = palsukan_get(monkeypatch, {"response_code": 0, "results": []})
    data.ambil_soal(5)
    assert dipanggil["params"] == {"amount": 5, "encode": "url3986"}


@pytest.mark.parametrize("kode", [1, 2, 3, 4, 5])
def test_ambil_soal_kode_error_jadi_pesan(monkeypatch, kode):
    palsukan_get(monkeypatch, {"response_code": kode, "results": []})
    with pytest.raises(data.OpenTDBError) as e:
        data.ambil_soal(10)
    assert e.value.kode == kode
    assert str(e.value) == data.PESAN_KODE[kode]


@pytest.mark.parametrize("jumlah", [0, 51])
def test_ambil_soal_jumlah_di_luar_batas(jumlah):
    with pytest.raises(data.OpenTDBError):
        data.ambil_soal(jumlah)


def test_ambil_kategori_diurutkan(monkeypatch):
    palsukan_get(monkeypatch, {"trivia_categories": [{"id": 23, "name": "History"},
                                                     {"id": 22, "name": "Geography"}]})
    assert data.ambil_kategori() == [{"id": 22, "nama": "Geography"}, {"id": 23, "nama": "History"}]


def test_hitung_soal(monkeypatch):
    palsukan_get(monkeypatch, {"category_id": 22, "category_question_count": {
        "total_question_count": 275, "total_easy_question_count": 80,
        "total_medium_question_count": 120, "total_hard_question_count": 75}})
    assert data.hitung_soal(22) == {"Semua": 275, "Mudah": 80, "Sedang": 120, "Sulit": 75}


def test_minta_token_gagal(monkeypatch):
    palsukan_get(monkeypatch, {"response_code": 3})
    with pytest.raises(data.OpenTDBError):
        data.minta_token()
