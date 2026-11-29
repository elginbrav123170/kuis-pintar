"""Bagian Brilly: tab Mulai Kuis (fitur 1 dan 2). Tab Kerjakan Soal menyusul."""

import pandas as pd
import streamlit as st

import data


@st.cache_data(ttl=24 * 3600, show_spinner="Mengambil daftar kategori...")
def _kategori():
    return data.ambil_kategori()


@st.cache_data(ttl=3600, show_spinner=False)
def _jumlah_tersedia(kategori_id):
    return data.hitung_soal(kategori_id)


def tampilkan_mulai_kuis():
    st.subheader("Pengaturan Kuis")

    try:
        daftar_kategori = _kategori()
    except data.OpenTDBError as e:
        st.error(str(e))
        return

    nama_ke_id = {"Semua kategori": None}
    nama_ke_id.update({k["nama"]: k["id"] for k in daftar_kategori})

    kiri, kanan = st.columns(2)
    with kiri:
        nama = st.text_input("Nama pemain", placeholder="nama kamu")
        kategori = st.selectbox(f"Kategori ({len(daftar_kategori)} kategori dari API)", list(nama_ke_id))
        kesulitan = st.selectbox("Tingkat kesulitan", list(data.KESULITAN))
    with kanan:
        jenis = st.selectbox("Jenis soal", list(data.JENIS))
        jumlah = st.slider("Jumlah soal", 5, data.MAKS_SOAL, 10)
        bahasa = st.radio("Bahasa soal", ["Inggris (asli)", "Indonesia (diterjemahkan AI)"], horizontal=True)

    kategori_id = nama_ke_id[kategori]
    if kategori_id:
        try:
            tersedia = _jumlah_tersedia(kategori_id)[kesulitan]
            st.caption(f"Tersedia {tersedia} soal untuk kategori dan kesulitan ini.")
            if jumlah > tersedia:
                st.warning("Jumlah soal melebihi yang tersedia. Kurangi jumlah soal.")
        except data.OpenTDBError as e:
            st.caption(f"Jumlah soal tersedia tidak bisa dicek: {e}")

    if st.button("▶ Mulai Kuis", type="primary"):
        if not nama.strip():
            st.warning("Isi nama pemain dulu.")
            return
        with st.spinner("Mengambil soal dari Open Trivia DB..."):
            try:
                if "token" not in st.session_state:
                    st.session_state.token = data.minta_token()
                soal = data.ambil_soal(
                    jumlah,
                    kategori_id=kategori_id,
                    kesulitan=data.KESULITAN[kesulitan],
                    jenis=data.JENIS[jenis],
                    token=st.session_state.token,
                )
            except data.OpenTDBError as e:
                st.error(str(e))
                return
        st.session_state.pengaturan = {
            "nama": nama.strip(),
            "kategori": kategori,
            "kesulitan": kesulitan,
            "jenis": jenis,
            "jumlah": jumlah,
            "bahasa": bahasa,
        }
        st.session_state.soal = soal
        st.success(f"{len(soal)} soal siap. Buka tab Kerjakan Soal untuk mulai.")

    if st.session_state.get("soal"):
        st.markdown("**Soal yang sudah diambil**")
        tabel = pd.DataFrame(st.session_state.soal)[["kategori", "kesulitan", "jenis", "soal"]]
        st.dataframe(tabel, width="stretch", hide_index=True)
