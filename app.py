"""Bagian Brilly: halaman utama Kuis Pintar."""

import streamlit as st

import ui_ekspor
import ui_hasil
import ui_kuis
import ui_tutor

st.set_page_config(page_title="Kuis Pintar", page_icon="🧠", layout="wide")

st.title("Kuis Pintar")
st.caption("Latihan pengetahuan umum dengan tutor AI")

# Fitur 11: catat soal yang waktunya habis sebelum sidebar dibuat, agar skornya langsung benar.
ui_kuis.cek_waktu_habis()

with st.sidebar:
    st.header("Sesi Berjalan")
    pengaturan = st.session_state.get("pengaturan")
    st.write(f"Pemain: {pengaturan['nama']}" if pengaturan else "Belum ada sesi.")
    skor, selesai, total = ui_kuis.ringkasan_skor()
    kiri, kanan = st.columns(2)
    kiri.metric("Skor", skor)
    kanan.metric("Soal", f"{selesai}/{total}")
    poin = ui_kuis.ringkasan_poin()
    if poin is not None:
        st.metric("⏱ Poin tantangan", poin, help=f"Batas waktu {pengaturan['batas_waktu']} detik per soal")
    st.header("Riwayat Sesi")
    riwayat = ui_kuis.riwayat_sesi()
    puncak = riwayat.puncak()
    if puncak:
        st.write(f"Dilihat: sesi #{puncak['nomor']} ({puncak['skor']}/{puncak['total']})")
    st.caption(f"{len(riwayat)} sesi tersimpan di stack.")
    kiri, kanan = st.columns(2)
    kiri.button("↶ Undo", on_click=riwayat.undo, disabled=not riwayat.bisa_undo(),
                help="Lihat sesi sebelumnya (pop)", width="stretch")
    kanan.button("Redo ↷", on_click=riwayat.redo, disabled=not riwayat.bisa_redo(),
                 help="Kembalikan sesi yang di-undo", width="stretch")



tab_mulai, tab_kerjakan, tab_hasil, tab_tutor, tab_ekspor = st.tabs(
    ["Mulai Kuis", "Kerjakan Soal", "Hasil & Visualisasi", "Tutor AI", "Ekspor"]
)


with tab_mulai:
    ui_kuis.tampilkan_mulai_kuis()
with tab_kerjakan:
    ui_kuis.tampilkan_kerjakan_soal()
with tab_hasil:
    ui_hasil.tampilkan_hasil()
with tab_tutor:
    ui_tutor.tampilkan_tutor()
with tab_ekspor:
    ui_ekspor.tampilkan_ekspor()

# Statistik cache ditulis setelah semua tab dijalankan agar angkanya sudah mencakup rerun ini.
with st.sidebar:
    st.header("Statistik Cache")
    for judul, c in ui_kuis.daftar_cache():
        stat = c.statistik()
        st.caption(f"**{judul}**: {stat['isi']} entri · hit {stat['hit']} · miss {stat['miss']} "
                   f"· rasio hit {stat['rasio_hit']}%")
    st.divider()
    st.caption("Sumber soal: [Open Trivia DB](https://opentdb.com) (CC BY-SA 4.0)")
