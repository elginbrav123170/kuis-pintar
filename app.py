"""Bagian Brilly: halaman utama Kuis Pintar."""

import streamlit as st

import ui_kuis

st.set_page_config(page_title="Kuis Pintar", page_icon="🧠", layout="wide")

st.title("Kuis Pintar")
st.caption("Latihan pengetahuan umum dengan tutor AI")

with st.sidebar:
    st.header("Sesi Berjalan")
    pengaturan = st.session_state.get("pengaturan")
    st.write(f"Pemain: {pengaturan['nama']}" if pengaturan else "Belum ada sesi.")
    skor, selesai, total = ui_kuis.ringkasan_skor()
    kiri, kanan = st.columns(2)
    kiri.metric("Skor", skor)
    kanan.metric("Soal", f"{selesai}/{total}")
    st.header("Riwayat Sesi")
    st.caption("Segera hadir (Raffiel: stack undo/redo).")
    st.header("Statistik Cache")
    st.caption("Segera hadir (Raffiel: hash table).")
    st.divider()
    st.caption("Sumber soal: [Open Trivia DB](https://opentdb.com) (CC BY-SA 4.0)")

tab_mulai, tab_kerjakan, tab_hasil, tab_tutor, tab_ekspor = st.tabs(
    ["Mulai Kuis", "Kerjakan Soal", "Hasil & Visualisasi", "Tutor AI", "Ekspor"]
)

with tab_mulai:
    ui_kuis.tampilkan_mulai_kuis()
with tab_kerjakan:
    ui_kuis.tampilkan_kerjakan_soal()
with tab_hasil:
    st.info("Tab Hasil & Visualisasi sedang dikerjakan.")
with tab_tutor:
    st.info("Tab Tutor AI sedang dikerjakan.")
with tab_ekspor:
    st.info("Tab Ekspor sedang dikerjakan.")
