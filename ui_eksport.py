"""Bagian Elgin: tab Ekspor (fitur 10). Impor riwayat JSON ada di tab Mulai Kuis (ui_kuis)."""

from datetime import datetime

import streamlit as st

import export




def tampilkan_ekspor():
    st.subheader("Ekspor Laporan")
    riwayat = st.session_state.get("riwayat")
    daftar_sesi = riwayat.semua() if riwayat is not None else []
    if not daftar_sesi:
        st.info("Belum ada sesi yang selesai. Laporan bisa diunduh setelah minimal satu kuis selesai.")
        return

    if not st.session_state.get("sesi_disimpan", True):
        st.caption("Kuis yang sedang berjalan belum ikut; laporan berisi sesi yang sudah selesai.")
    jumlah_soal = sum(len(s["jawaban"]) for s in daftar_sesi)
    st.caption(f"{len(daftar_sesi)} sesi, {jumlah_soal} soal.")

    st.markdown("**Sheet 1: Soal**")
    st.dataframe(export.tabel_soal(daftar_sesi), width="stretch", hide_index=True)
    st.markdown("**Sheet 2: Ringkasan Kategori**")
    st.dataframe(export.tabel_ringkasan(daftar_sesi), width="stretch", hide_index=True)

    nama = (st.session_state.get("pengaturan") or {}).get("nama") or daftar_sesi[-1]["nama"] or "pemain"
    dasar = f"kuis-pintar-{'-'.join(nama.lower().split())}-{datetime.now():%Y%m%d-%H%M}"
    kiri, kanan = st.columns(2)
    kiri.download_button("⬇ Unduh Excel (.xlsx)", export.ke_excel(daftar_sesi), f"{dasar}.xlsx",
                         "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                         type="primary", width="stretch")
    kanan.download_button("⬇ Unduh JSON", export.ke_json(daftar_sesi), f"{dasar}.json", "application/json",
                          width="stretch")
    st.caption("File JSON bisa diunggah lagi di tab Mulai Kuis untuk melanjutkan progres.")
