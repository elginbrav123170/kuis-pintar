"""Bagian Elgin: tab Hasil & Visualisasi.

Sudah ada: fitur 5 (ringkasan skor, statistik dan peringkat per kategori/kesulitan) dan
fitur 6 (sesi yang ditampilkan mengikuti undo/redo stack, tabel riwayat sesi, pencarian soal), dan
fitur 8 (grafik batang akurasi per kategori, donut benar/salah/dilewati, garis progres antar-sesi), dan
fitur 11 (ringkasan poin mode tantangan waktu dan kolom poin di riwayat sesi).
"""



import pandas as pd
import streamlit as st

import charts
import data_contoh
import search
import sorting
import statistik
import ui_kuis

LABEL_KESULITAN = {"easy": "Mudah", "medium": "Sedang", "hard": "Sulit"}
URUTAN_KESULITAN = {"easy": 0, "medium": 1, "hard": 2}
KOLOM = {"benar": "Benar", "salah": "Salah", "dilewati": "Dilewati", "total": "Total", "akurasi": "Akurasi %"}
URUTAN_SOAL = {
    "Urutan dikerjakan": None,
    "Kategori (A-Z)": lambda j: j["kategori"],
    "Status (salah dulu)": lambda j: {"salah": 0, "dilewati": 1, "benar": 2}[j["status"]],
    "Kesulitan (sulit dulu)": lambda j: -URUTAN_KESULITAN.get(j["kesulitan"], -1),
}


def sesi_ditampilkan():
    """(judul, jawaban, total_soal) untuk sesi yang sedang dilihat.

    Kuis yang masih berjalan selalu ditampilkan. Jika tidak ada, yang tampil adalah puncak
    stack riwayat, sehingga tombol undo/redo di sidebar mengganti sesi di tab ini.
    """
    if ui_kuis.sesi_berjalan():
        return "Sesi berjalan", st.session_state.get("jawaban", []), len(st.session_state.get("soal", []))
    sesi = ui_kuis.riwayat_sesi().puncak()
    if sesi is None:
        return None, [], 0
    return f"Sesi #{sesi['nomor']} · {sesi['nama']} · {sesi['waktu'].replace('T', ' ')}", sesi["jawaban"], sesi["total"]


def tampilkan_hasil():
    judul, jawaban, total_soal = sesi_ditampilkan()
    semua_sesi = ui_kuis.riwayat_sesi().semua()
    if not jawaban:
        st.info("Belum ada soal yang dijawab. Kerjakan kuis dulu di tab Kerjakan Soal.")
        if not st.toggle("Tampilkan contoh dengan data contoh", key="pakai_contoh"):
            return
        semua_sesi = data_contoh.sesi_contoh()
        sesi = semua_sesi[-1]
        judul, jawaban, total_soal = "Data contoh (bukan hasil kamu)", sesi["jawaban"], sesi["total"]
        _tampilkan_statistik(judul, jawaban, total_soal, semua_sesi)
        _tampilkan_garis(semua_sesi)
        return
    _tampilkan_statistik(judul, jawaban, total_soal, semua_sesi)
    _tampilkan_garis(semua_sesi)
    st.divider()
    _tampilkan_riwayat()


def _tampilkan_statistik(judul, jawaban, total_soal, semua_sesi):
    st.markdown(f"##### {judul}")
    c = statistik.hitung_status(jawaban)
    if len(jawaban) < total_soal:
        st.caption(f"Sesi masih berjalan: {len(jawaban)} dari {total_soal} soal sudah selesai.")

    kolom = st.columns(5)
    kolom[0].metric("Skor", f"{c['benar']}/{total_soal}")
    kolom[1].metric("Benar", c["benar"])
    kolom[2].metric("Salah", c["salah"])
    kolom[3].metric("Dilewati", c["dilewati"])
    kolom[4].metric("Akurasi", f"{statistik.akurasi(c)}%")
    if any("poin" in j for j in jawaban):
        ui_kuis.tampilkan_ringkasan_tantangan(jawaban, total_soal)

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

    # Fitur 8: grafik batang (akurasi per kategori) dan donut (benar/salah/dilewati)
    kiri, kanan = st.columns([3, 2])
    with kiri:
        st.altair_chart(charts.grafik_batang(peringkat), width="stretch")
    with kanan:
        cakupan = "Sesi ini"
        if semua_sesi:
            cakupan = st.radio("Donut untuk", ["Sesi ini", "Seluruh riwayat"], horizontal=True, key="cakupan_donut")
        sumber = jawaban if cakupan == "Sesi ini" else [j for s in semua_sesi for j in s["jawaban"]]
        st.altair_chart(charts.grafik_donut(statistik.hitung_status(sumber)), width="stretch")


def _tampilkan_garis(semua_sesi):
    """Fitur 8: grafik garis progres skor dari sesi ke sesi (dari stack riwayat)."""
    if len(semua_sesi) < 2:
        st.caption("Grafik garis progres skor muncul setelah minimal 2 sesi selesai.")
        return
    st.altair_chart(charts.grafik_garis(semua_sesi), width="stretch")


def _tampilkan_riwayat():
    """Fitur 6: tabel riwayat sesi (merge sort) dan pencarian soal (linear search)."""
    semua = ui_kuis.riwayat_sesi().semua()
    st.markdown("#### Riwayat sesi")
    if not semua:
        st.caption("Belum ada sesi yang selesai. Sesi masuk riwayat (stack) setelah semua soal dikerjakan.")
        return

    cara = st.radio("Urutkan sesi", list(sorting.URUTAN_SESI), horizontal=True, key="urut_sesi")
    baris = [{"Sesi": f"#{s['nomor']}", "Pemain": s["nama"], "Waktu": s["waktu"].replace("T", " "),
              "Kategori": s["pengaturan"].get("kategori", "-"), "Skor": f"{s['skor']}/{s['total']}",
              "Persen": s["persen"],
              "Poin": "-" if s.get("poin") is None else s["poin"]} for s in sorting.urutkan_sesi(semua, cara)]
    st.dataframe(pd.DataFrame(baris), width="stretch", hide_index=True)

    st.markdown("#### Cari soal di riwayat")
    kiri, kanan = st.columns([3, 2])
    kata_kunci = kiri.text_input("Kata kunci (teks soal atau kategori)", key="kata_kunci",
                                 placeholder="misalnya: planet, History")
    urutan = kanan.selectbox("Urutkan soal", list(URUTAN_SOAL), key="urut_soal")
    hasil = search.cari_di_riwayat(semua, kata_kunci)
    if URUTAN_SOAL[urutan]:
        hasil = sorting.merge_sort(hasil, kunci=URUTAN_SOAL[urutan])
    st.caption(f"{len(hasil)} soal ditemukan dari {sum(len(s['jawaban']) for s in semua)} soal di riwayat.")
    if hasil:
        tabel = pd.DataFrame(hasil).reindex(columns=["sesi", "kategori", "kesulitan", "soal", "jawaban_pengguna",
                                                     "jawaban_benar", "status", "poin"])
        if tabel["poin"].isna().all():
            tabel = tabel.drop(columns="poin")
        tabel["kesulitan"] = tabel["kesulitan"].map(lambda k: LABEL_KESULITAN.get(k, k))
        st.dataframe(tabel.rename(columns={"sesi": "Sesi", "kategori": "Kategori", "kesulitan": "Kesulitan",
                                           "soal": "Soal", "jawaban_pengguna": "Jawaban kamu",
                                           "jawaban_benar": "Jawaban benar", "status": "Status", "poin": "Poin"}),
                     width="stretch", hide_index=True)
