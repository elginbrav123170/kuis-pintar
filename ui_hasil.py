"""Bagian Elgin: tab Hasil & Visualisasi.

Sudah ada: fitur 5 (ringkasan skor, statistik dan peringkat per kategori/kesulitan).
Grafik (fitur 8) dan riwayat soal (fitur 6) menyusul.
"""

import pandas as pd
import streamlit as st

import sorting
import statistik

LABEL_KESULITAN = {"easy": "Mudah", "medium": "Sedang", "hard": "Sulit"}
URUTAN_KESULITAN = {"easy": 0, "medium": 1, "hard": 2}
KOLOM = {"benar": "Benar", "salah": "Salah", "dilewati": "Dilewati", "total": "Total", "akurasi": "Akurasi %"}


def tampilkan_hasil():
    jawaban = st.session_state.get("jawaban", [])
    if not jawaban:
        st.info("Belum ada soal yang dijawab. Kerjakan kuis dulu di tab Kerjakan Soal.")
        return

    total_soal = len(st.session_state.get("soal", []))
    c = statistik.hitung_status(jawaban)
    if len(jawaban) < total_soal:
        st.caption(f"Sesi masih berjalan: {len(jawaban)} dari {total_soal} soal sudah selesai.")

    kolom = st.columns(5)
    kolom[0].metric("Skor", f"{c['benar']}/{total_soal}")
    kolom[1].metric("Benar", c["benar"])
    kolom[2].metric("Salah", c["salah"])
    kolom[3].metric("Dilewati", c["dilewati"])
    kolom[4].metric("Akurasi", f"{statistik.akurasi(c)}%")

    kiri, kanan = st.columns([3, 2])
    with kiri:
        st.markdown("**Peringkat kategori** (akurasi terendah dulu)")
        peringkat = sorting.peringkat_kategori(statistik.statistik_per(jawaban, "kategori"))
        tabel = pd.DataFrame(peringkat).rename(columns={"kategori": "Kategori", **KOLOM})
        tabel.insert(0, "#", range(1, len(tabel) + 1))
        st.dataframe(tabel, width="stretch", hide_index=True)
        if peringkat and peringkat[0]["akurasi"] < 100:
            st.caption(f"Kategori terlemah: **{peringkat[0]['kategori']}** ({peringkat[0]['akurasi']}%).")
    with kanan:
        st.markdown("**Per tingkat kesulitan**")
        per_kesulitan = sorting.merge_sort(statistik.statistik_per(jawaban, "kesulitan"),
                                           kunci=lambda b: URUTAN_KESULITAN.get(b["kesulitan"], 9))
        tabel = pd.DataFrame(per_kesulitan)
        tabel["kesulitan"] = tabel["kesulitan"].map(lambda k: LABEL_KESULITAN.get(k, k))
        st.dataframe(tabel.rename(columns={"kesulitan": "Kesulitan", **KOLOM}), width="stretch", hide_index=True)

    st.caption("Grafik batang, donut, dan garis menyusul di fitur 8.")
