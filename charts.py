"""Bagian Elgin: grafik batang, donut, dan garis dengan Altair (fitur 8).

Setiap fungsi mengembalikan objek alt.Chart yang ditampilkan dengan st.altair_chart.
Altair sudah ikut terpasang bersama Streamlit.
"""

import altair as alt
import pandas as pd


WARNA_STATUS = {"benar": "#2e9d5b", "salah": "#d64545", "dilewati": "#9aa3ad"}
LABEL_STATUS = {"benar": "Benar", "salah": "Salah", "dilewati": "Dilewati"}


def grafik_batang(peringkat):
    """Akurasi per kategori. peringkat: hasil sorting.peringkat_kategori (terlemah dulu).

    Urutan sumbu Y mengikuti urutan list, jadi kategori terlemah ada di paling atas.
    """
    df = pd.DataFrame(peringkat, columns=["kategori", "akurasi", "benar", "total"])
    urutan = list(df["kategori"])
    dasar = alt.Chart(df).encode(
        y=alt.Y("kategori:N", sort=urutan, title=None, axis=alt.Axis(labelLimit=220)),
        x=alt.X("akurasi:Q", title="Akurasi (%)", scale=alt.Scale(domain=[0, 100])),
    )
    batang = dasar.mark_bar(color="#3b6fd8", cornerRadiusEnd=3).encode(
        tooltip=[alt.Tooltip("kategori:N", title="Kategori"), alt.Tooltip("akurasi:Q", title="Akurasi %"),
                 alt.Tooltip("benar:Q", title="Benar"), alt.Tooltip("total:Q", title="Total")],
    )
    # Warna abu-abu agar angka terbaca di tema terang maupun gelap
    label = dasar.mark_text(align="left", dx=4, color="#8a94a0").encode(text=alt.Text("akurasi:Q", format=".1f"))
    # Tinggi pakai Step (tinggi per kategori), bukan angka tetap: dengan angka tetap, judul grafik
    # ikut memakan tinggi itu di Streamlit sehingga batang kategori bisa gepeng menjadi satu garis.
    return (batang + label).properties(title="Akurasi per kategori", height=alt.Step(36))


def grafik_donut(counter):
    """Proporsi benar/salah/dilewati. counter: hasil statistik.hitung_status."""
    df = pd.DataFrame([{"status": LABEL_STATUS[s], "jumlah": counter[s]} for s in WARNA_STATUS])
    return alt.Chart(df).mark_arc(innerRadius=60).encode(
        theta=alt.Theta("jumlah:Q"),
        color=alt.Color("status:N", title="Status",
                        scale=alt.Scale(domain=list(LABEL_STATUS.values()), range=list(WARNA_STATUS.values()))),
        tooltip=[alt.Tooltip("status:N", title="Status"), alt.Tooltip("jumlah:Q", title="Jumlah")],
    ).properties(title="Benar, salah, dan dilewati", height=260)


def grafik_garis(daftar_sesi):
    """Perkembangan skor (persen benar) dari sesi ke sesi, urut nomor sesi."""
    df = pd.DataFrame([{"sesi": s["nomor"], "persen": s["persen"], "skor": f"{s['skor']}/{s['total']}",
                        "waktu": s["waktu"].replace("T", " ")} for s in daftar_sesi],
                      columns=["sesi", "persen", "skor", "waktu"]).sort_values("sesi")
    return alt.Chart(df).mark_line(point=True, color="#3b6fd8").encode(
        x=alt.X("sesi:O", title="Sesi ke-", axis=alt.Axis(labelAngle=0)),
        y=alt.Y("persen:Q", title="Skor (%)", scale=alt.Scale(domain=[0, 100])),
        tooltip=[alt.Tooltip("sesi:O", title="Sesi"), alt.Tooltip("skor:N", title="Skor"),
                 alt.Tooltip("persen:Q", title="Persen"), alt.Tooltip("waktu:N", title="Waktu")],
    ).properties(title="Progres skor antar-sesi", height=260)
