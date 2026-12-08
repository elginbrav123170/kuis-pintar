"""Tes charts.py dan data_contoh.py (fitur 8)."""

import charts
import data_contoh
import sorting
import statistik


def _data(chart):
    spec = chart.to_dict()
    nama = next(iter(spec["datasets"]))
    return spec, spec["datasets"][nama]


def test_data_contoh_tiga_sesi_skor_naik():
    sesi = data_contoh.sesi_contoh()
    assert [s["nomor"] for s in sesi] == [1, 2, 3]
    assert [s["skor"] for s in sesi] == [2, 4, 4]
    assert all(s["total"] == 5 for s in sesi)


def test_grafik_batang_urut_terlemah_dulu():
    jawaban = data_contoh.JAWABAN_1
    peringkat = sorting.peringkat_kategori(statistik.statistik_per(jawaban, "kategori"))
    spec, baris = _data(charts.grafik_batang(peringkat))
    assert spec["layer"][0]["mark"]["type"] == "bar"
    assert [b["kategori"] for b in baris] == ["Science & Nature", "Geography", "History"]
    assert spec["layer"][0]["encoding"]["y"]["sort"] == ["Science & Nature", "Geography", "History"]


def test_grafik_donut_tiga_status():
    c = statistik.hitung_status(data_contoh.JAWABAN_1)
    spec, baris = _data(charts.grafik_donut(c))
    assert spec["mark"]["type"] == "arc" and spec["mark"]["innerRadius"] == 60
    assert {b["status"]: b["jumlah"] for b in baris} == {"Benar": 2, "Salah": 2, "Dilewati": 1}


def test_grafik_garis_urut_nomor_sesi():
    sesi = data_contoh.sesi_contoh()[::-1]
    spec, baris = _data(charts.grafik_garis(sesi))
    assert spec["mark"]["type"] == "line"
    assert [(b["sesi"], b["persen"]) for b in baris] == [(1, 40.0), (2, 80.0), (3, 80.0)]


def test_grafik_tetap_jadi_walau_data_kosong():
    charts.grafik_batang([]).to_dict()
    charts.grafik_garis([]).to_dict()
    charts.grafik_donut(statistik.hitung_status([])).to_dict()


def test_tinggi_batang_per_kategori_dan_label_sesi_tegak():
    # Tinggi tetap membuat batang gepeng di Streamlit (judul ikut memakan tinggi), jadi pakai Step.
    peringkat = sorting.peringkat_kategori(statistik.statistik_per(data_contoh.JAWABAN_1, "kategori"))
    assert charts.grafik_batang(peringkat).to_dict()["height"] == {"step": 36}
    garis = charts.grafik_garis(data_contoh.sesi_contoh()).to_dict()
    assert garis["encoding"]["x"]["axis"]["labelAngle"] == 0
