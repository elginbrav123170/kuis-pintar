"""Bagian Elgin: tab Tutor AI dan tombol "Minta penjelasan AI" di tab Kerjakan Soal (fitur 9)."""


import streamlit as st


import ai_tutor
import cache


def cache_ai():
    """Fitur 7 + 9: cache hash table penjelasan Gemini (tanpa kedaluwarsa), disimpan di cache/ai.json."""
    if "cache_ai" not in st.session_state:
        st.session_state.cache_ai = cache.CacheHash(berkas=cache.path_cache("ai"))
    return st.session_state.cache_ai


def _rahasia(nama, bawaan=None):
    try:
        return st.secrets.get(nama, bawaan)
    except Exception:       # belum ada file .streamlit/secrets.toml
        return bawaan


def _minta(catatan):
    """Memanggil Gemini lewat cache. Mengembalikan (teks, dari_cache) atau (None, None) jika gagal."""
    try:
        klien = None
        if ai_tutor.kunci_cache(catatan) not in cache_ai():
            klien = ai_tutor.buat_klien(_rahasia("GEMINI_API_KEY"))
        with st.spinner("Meminta penjelasan dari Gemini..."):
            return ai_tutor.jelaskan(catatan, klien, cache_ai(), _rahasia("GEMINI_MODEL", ai_tutor.MODEL_BAWAAN))
    except ai_tutor.TutorError as e:
        st.error(str(e))
        return None, None


def _tampilkan_penjelasan(teks, dari_cache):
    with st.container(border=True):
        st.markdown(teks)
        st.caption("Diambil dari cache, Gemini tidak dipanggil ulang." if dari_cache
                   else "Penjelasan dari Gemini, disimpan di cache.")


def kotak_penjelasan(catatan, kunci_tombol):
    """Tombol + penjelasan untuk satu soal salah. Penjelasan yang sudah ada di cache langsung tampil."""
    kunci = ai_tutor.kunci_cache(catatan)
    if kunci in cache_ai():
        _tampilkan_penjelasan(*ai_tutor.jelaskan(catatan, None, cache_ai()))
        return
    if st.button("Minta penjelasan AI", key=kunci_tombol, icon="💡"):
        teks, dari_cache = _minta(catatan)
        if teks:
            _tampilkan_penjelasan(teks, dari_cache)


def _semua_jawaban():
    """Jawaban sesi berjalan (jika belum masuk riwayat) ditambah semua sesi di stack riwayat."""
    hasil = []
    riwayat = st.session_state.get("riwayat")
    if riwayat is not None:
        for sesi in riwayat.semua()[::-1]:          # sesi terbaru dulu
            hasil += [{"sesi": f"Sesi #{sesi['nomor']}", **j} for j in sesi["jawaban"]]
    if not st.session_state.get("sesi_disimpan", True):
        hasil = [{"sesi": "Sesi berjalan", **j} for j in st.session_state.get("jawaban", [])] + hasil
    return hasil


def tampilkan_tutor():
    st.subheader("Tutor AI")
    st.caption("Gemini hanya menjelaskan soal yang kamu jawab salah, agar pemakaian token hemat. "
               "Soal yang dijawab benar atau dilewati tidak dikirim ke AI.")
    salah = ai_tutor.soal_salah(_semua_jawaban())
    if not salah:
        st.info("Belum ada soal yang dijawab salah. Kerjakan kuis dulu di tab Kerjakan Soal.")
        return

    pilih = st.selectbox(
        f"Pilih soal yang salah ({len(salah)} soal)",
        range(len(salah)),
        format_func=lambda i: f"{salah[i]['sesi']} · {salah[i]['kategori']} · {salah[i]['soal'][:80]}",
        key="tutor_pilih",
    )
    catatan = salah[pilih]
    with st.container(border=True):
        st.markdown(f"**{catatan['soal']}**")
        kiri, kanan = st.columns(2)
        kiri.error(f"Jawaban kamu: {catatan['jawaban_pengguna']}")
        kanan.success(f"Jawaban benar: {catatan['jawaban_benar']}")
    kotak_penjelasan(catatan, f"tutor_{ai_tutor.kunci_cache(catatan)}")
    if not _rahasia("GEMINI_API_KEY"):
        st.caption("API key Gemini belum diatur di .streamlit/secrets.toml.")
