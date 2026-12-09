"""Tes tantangan.py: batas waktu, bonus kecepatan, dan ringkasan poin (fitur 11)."""

import tantangan


def test_sisa_waktu_dan_waktu_habis():
    assert tantangan.sisa_waktu(100.0, 20, waktu=105.0) == 15.0
    assert tantangan.sisa_waktu(100.0, 20, waktu=130.0) == 0.0     # tidak pernah negatif
    assert not tantangan.waktu_habis(100.0, 20, waktu=119.9)
    assert tantangan.waktu_habis(100.0, 20, waktu=120.0)


def test_bonus_makin_cepat_makin_besar():
    assert tantangan.hitung_bonus(0, 20) == tantangan.BONUS_MAKS
    assert tantangan.hitung_bonus(5, 20) == 8       # sisa 15/20 x 10 = 7,5 -> 8
    assert tantangan.hitung_bonus(10, 20) == 5
    assert tantangan.hitung_bonus(19, 20) == 1
    assert tantangan.hitung_bonus(20, 20) == 0
    assert tantangan.hitung_bonus(25, 20) == 0
    bonus = [tantangan.hitung_bonus(t, 30) for t in range(0, 31)]
    assert bonus == sorted(bonus, reverse=True)


def test_hanya_jawaban_benar_dapat_poin():
    assert tantangan.hitung_poin("benar", 4, 20) == {"poin_dasar": 10, "bonus": 8, "poin": 18}
    assert tantangan.hitung_poin("salah", 1, 20)["poin"] == 0
    assert tantangan.hitung_poin("dilewati", 1, 20)["poin"] == 0


def test_ringkasan_sesi():
    jawaban = [
        {"status": "benar", "lama_jawab": 2.0, "bonus": 9, "poin": 19},
        {"status": "salah", "lama_jawab": 6.0, "bonus": 0, "poin": 0},
        {"status": "dilewati", "lama_jawab": 20.0, "bonus": 0, "poin": 0, "habis_waktu": True},
        {"status": "benar", "lama_jawab": 10.0, "bonus": 5, "poin": 15},
    ]
    r = tantangan.ringkasan(jawaban, 4)
    assert r == {"poin": 34, "poin_maks": 80, "bonus": 14, "rata_waktu": 6.0, "tercepat": 2.0, "habis_waktu": 1}


def test_ringkasan_tanpa_data_waktu():
    r = tantangan.ringkasan([{"status": "benar"}], 1)
    assert r["poin"] == 0 and r["rata_waktu"] is None and r["tercepat"] is None


# ---------- integrasi dengan riwayat (fitur 6), pengurutan, dan ekspor (fitur 10) ----------

from datetime import datetime  # noqa: E402

import export  # noqa: E402
import history  # noqa: E402
import sorting  # noqa: E402


def _jawaban_tantangan():
    def j(i, status, lama, habis=False):
        p = tantangan.hitung_poin(status, lama, 20)
        return {"id": f"id{i}", "kategori": "History", "kesulitan": "easy", "jenis": "multiple",
                "soal": f"Soal {i}", "pilihan": ["A", "B"], "jawaban_benar": "A",
                "jawaban_pengguna": None if habis else ("A" if status == "benar" else "B"),
                "status": status, "lama_jawab": lama, "habis_waktu": habis, **p}
    return [j(1, "benar", 4.0), j(2, "salah", 7.5), j(3, "dilewati", 20.0, True)]


def _sesi_tantangan(nomor=1):
    pengaturan = {"nama": "Ani", "kategori": "History", "tantangan": True, "batas_waktu": 20}
    return history.buat_sesi(nomor, pengaturan, _jawaban_tantangan(), 3, datetime(2026, 12, 9, 10, 0))


def test_sesi_tantangan_menyimpan_poin_dan_sesi_biasa_tidak():
    assert _sesi_tantangan()["poin"] == 18
    assert history.buat_sesi(1, {"nama": "Budi"}, [{"status": "benar"}], 1)["poin"] is None


def test_urutkan_sesi_poin_tertinggi_sesi_biasa_di_bawah():
    biasa = history.buat_sesi(2, {"nama": "Budi"}, [{"status": "benar"}], 1, datetime(2026, 12, 9, 11, 0))
    tinggi = {**_sesi_tantangan(3), "poin": 40}
    urut = sorting.urutkan_sesi([biasa, _sesi_tantangan(1), tinggi], "Poin tantangan tertinggi")
    assert [s["nomor"] for s in urut] == [3, 1, 2]


def test_excel_dapat_kolom_poin_hanya_jika_ada_sesi_tantangan():
    biasa = history.buat_sesi(2, {"nama": "Budi"}, [], 0)
    assert "Poin" not in export.tabel_soal([biasa]).columns
    df = export.tabel_soal([_sesi_tantangan(), biasa])
    assert list(df.columns[-3:]) == ["Waktu jawab (dtk)", "Bonus", "Poin"]
    assert list(df["Poin"]) == [18, 0, 0]
    assert export.ke_excel([_sesi_tantangan()])[:2] == b"PK"


def test_json_bolak_balik_menyimpan_poin():
    hasil = export.dari_json(export.ke_json([_sesi_tantangan()]))
    assert hasil[0]["poin"] == 18
    assert [j["habis_waktu"] for j in hasil[0]["jawaban"]] == [False, False, True]
    assert tantangan.ringkasan(hasil[0]["jawaban"], hasil[0]["total"])["poin"] == 18
