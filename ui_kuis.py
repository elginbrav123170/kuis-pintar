"""Bagian Brilly: tab Mulai Kuis (fitur 1, 2, 4) dan tab Kerjakan Soal (fitur 3).

Fitur 6: sesi yang selesai di-push ke stack riwayat (history.RiwayatSesi).
Fitur 7: daftar kategori dan jumlah soal diambil lewat cache hash table (cache.CacheHash).
Fitur 9: tombol "Minta penjelasan AI" untuk jawaban yang salah (ui_tutor).
Fitur 10: unggah riwayat JSON; sesi lama masuk stack dan ID soalnya masuk set.
Fitur 11 (tambahan): mode tantangan waktu. Batas waktu per soal dengan hitung mundur, bonus poin
untuk jawaban cepat, dan soal yang kehabisan waktu dicatat sebagai dilewati.
"""



import math

import pandas as pd
import streamlit as st

import antrean
import cache
import data
import export
import history
import tantangan
import ui_tutor


def cache_api():
    """Fitur 7: cache hash table untuk data Open Trivia DB (berlaku 1 jam), disimpan di cache/api.json."""
    if "cache_api" not in st.session_state:
        st.session_state.cache_api = cache.CacheHash(ttl_detik=3600, berkas=cache.path_cache("api"))
    return st.session_state.cache_api


def _kategori():
    with st.spinner("Mengambil daftar kategori..."):
        return cache_api().ambil_atau_hitung(("kategori",), data.ambil_kategori)


def _jumlah_tersedia(kategori_id):
    return cache_api().ambil_atau_hitung(("jumlah", kategori_id), lambda: data.hitung_soal(kategori_id))


# ---------- state sesi ----------

def _id_terlihat():
    """Set ID soal yang sudah pernah muncul (bertahan antarsesi selama aplikasi terbuka)."""
    if "id_terlihat" not in st.session_state:
        st.session_state.id_terlihat = set()
    return st.session_state.id_terlihat


def riwayat_sesi():
    """Stack riwayat sesi (fitur 6), satu per pengguna selama aplikasi terbuka."""
    if "riwayat" not in st.session_state:
        st.session_state.riwayat = history.RiwayatSesi()
    return st.session_state.riwayat


def sesi_berjalan():
    """True jika ada kuis yang belum selesai (belum masuk stack riwayat)."""
    return "antrean" in st.session_state and not st.session_state.get("sesi_disimpan", False)


def _simpan_sesi():
    """Fitur 6: push sesi yang baru selesai ke stack riwayat (sekali saja per sesi)."""
    if st.session_state.get("sesi_disimpan"):
        return
    r = riwayat_sesi()
    r.push(history.buat_sesi(r.nomor_berikutnya(), st.session_state.pengaturan,
                             st.session_state.jawaban, len(st.session_state.soal)))
    st.session_state.sesi_disimpan = True


def _mulai_sesi(soal):
    st.session_state.soal = soal
    st.session_state.antrean = antrean.AntreanSoal(soal)
    st.session_state.jawaban = []          # list of dict, satu per soal yang sudah final
    st.session_state.item_aktif = None     # {"soal", "dilewati"} yang sedang tampil
    st.session_state.urutan_pilihan = []
    st.session_state.umpan_balik = None    # catatan jawaban terakhir (untuk kotak benar/salah)
    st.session_state.sesi_disimpan = False
    # Fitur 11: hitung mundur baru berjalan setelah tombol "Mulai tantangan" di tab Kerjakan Soal ditekan,
    # agar waktu soal pertama tidak terpakai selama pengguna masih di tab Mulai Kuis.
    st.session_state.tantangan_siap = not st.session_state.pengaturan.get("tantangan")
    _ambil_soal_berikutnya()


def _ambil_soal_berikutnya():
    st.session_state.umpan_balik = None
    q = st.session_state.antrean
    if q.kosong():
        st.session_state.item_aktif = None
        _simpan_sesi()
        return
    item = q.dequeue()
    st.session_state.item_aktif = item
    st.session_state.urutan_pilihan = antrean.susun_pilihan(item["soal"])
    st.session_state.waktu_mulai = tantangan.sekarang()   # fitur 11: hitung mundur mulai dari sini


# ---------- fitur 11: mode tantangan waktu ----------

def mode_tantangan():
    """True jika sesi yang sedang berjalan memakai mode tantangan waktu."""
    return bool((st.session_state.get("pengaturan") or {}).get("tantangan")) and "antrean" in st.session_state


def _mulai_tantangan():
    st.session_state.tantangan_siap = True
    st.session_state.waktu_mulai = tantangan.sekarang()


def _batas_waktu():
    return st.session_state.pengaturan["batas_waktu"]


def _lama_jawab():
    return round(tantangan.sekarang() - st.session_state.waktu_mulai, 1)


def _catat_habis_waktu():
    soal = st.session_state.item_aktif["soal"]
    st.session_state.umpan_balik = _catat(soal, None, "dilewati", lama_jawab=float(_batas_waktu()),
                                          habis_waktu=True, poin_dasar=0, bonus=0, poin=0)


def cek_waktu_habis():
    """Dipanggil di awal setiap rerun: catat soal yang waktunya habis sebelum dijawab.

    Diletakkan sebelum sidebar dibuat agar skor dan jumlah soal di sidebar langsung benar.
    """
    if not mode_tantangan() or not st.session_state.get("tantangan_siap") or st.session_state.get("item_aktif") is None:
        return
    if st.session_state.umpan_balik is None and tantangan.waktu_habis(st.session_state.waktu_mulai, _batas_waktu()):
        _catat_habis_waktu()


def ringkasan_poin():
    """Poin tantangan sesi berjalan, atau None jika mode tantangan tidak aktif."""
    if not mode_tantangan():
        return None
    return tantangan.total_poin(st.session_state.get("jawaban", []))


@st.fragment(run_every=1)
def _hitung_mundur():
    """Bar hitung mundur yang diperbarui setiap detik tanpa memuat ulang seluruh halaman.

    Saat waktu habis, seluruh aplikasi di-rerun agar cek_waktu_habis mencatat soalnya.
    """
    if st.session_state.get("umpan_balik") is not None or st.session_state.get("item_aktif") is None:
        return
    batas = _batas_waktu()
    sisa = tantangan.sisa_waktu(st.session_state.waktu_mulai, batas)
    if sisa <= 0:
        st.rerun(scope="app")
    bonus = tantangan.hitung_bonus(batas - sisa, batas)
    st.progress(sisa / batas, text=f"⏱ Sisa waktu: **{math.ceil(sisa)} detik** · bonus jika benar sekarang: +{bonus}")


def _catat(soal, jawaban_pengguna, status, **tambahan):
    catatan = {
        "id": soal["id"],
        "kategori": soal["kategori"],
        "kesulitan": soal["kesulitan"],
        "jenis": soal["jenis"],
        "soal": soal["soal"],
        "pilihan": soal["pilihan"],
        "jawaban_benar": soal["jawaban_benar"],
        "jawaban_pengguna": jawaban_pengguna,
        "status": status,
        **tambahan,   # fitur 11: lama_jawab, poin_dasar, bonus, poin, habis_waktu
    }
    st.session_state.jawaban.append(catatan)
    return catatan


def _jawab(kunci_radio):
    pilihan = st.session_state.get(kunci_radio)
    if pilihan is None:
        st.session_state.peringatan = "Pilih salah satu jawaban dulu."
        return
    soal = st.session_state.item_aktif["soal"]
    status = "benar" if pilihan == soal["jawaban_benar"] else "salah"
    if not mode_tantangan():
        st.session_state.umpan_balik = _catat(soal, pilihan, status)
        return
    lama = _lama_jawab()
    if lama >= _batas_waktu():   # tombol ditekan setelah waktu habis: jawaban tidak dihitung
        _catat_habis_waktu()
        return
    st.session_state.umpan_balik = _catat(soal, pilihan, status, lama_jawab=lama, habis_waktu=False,
                                          **tantangan.hitung_poin(status, lama, _batas_waktu()))


def _lewati():
    item = st.session_state.item_aktif
    if not st.session_state.antrean.lewati(item):
        _catat(item["soal"], None, "dilewati")
    _ambil_soal_berikutnya()


def ringkasan_skor():
    """(skor, jumlah_selesai, total_soal) untuk sidebar dan tab."""
    jawaban = st.session_state.get("jawaban", [])
    skor = sum(1 for j in jawaban if j["status"] == "benar")
    return skor, len(jawaban), len(st.session_state.get("soal", []))


def impor_riwayat(daftar_sesi):
    """Fitur 10: push sesi dari file ke stack riwayat (diberi nomor lanjutan) dan ID soalnya ke set."""
    r = riwayat_sesi()
    for sesi in daftar_sesi:
        r.push({**sesi, "nomor": r.nomor_berikutnya()})
    baru = export.id_soal(daftar_sesi) - _id_terlihat()
    _id_terlihat().update(baru)
    return len(baru)


def _tampilkan_unggah():
    with st.expander("📂 Lanjutkan progres: unggah riwayat JSON"):
        berkas = st.file_uploader("File riwayat dari tab Ekspor", type=["json"], key="unggah_riwayat")
        if berkas is None:
            return
        diimpor = st.session_state.get("berkas_diimpor")
        if diimpor and diimpor[0] == berkas.file_id:
            st.success(diimpor[1])
            return
        try:
            daftar_sesi = export.dari_json(berkas.getvalue())
        except ValueError as e:
            st.error(str(e))
            return
        st.caption(f"Isi file: {len(daftar_sesi)} sesi, {sum(len(s['jawaban']) for s in daftar_sesi)} soal.")
        if st.button("Muat riwayat"):
            id_baru = impor_riwayat(daftar_sesi)
            st.session_state.berkas_diimpor = (
                berkas.file_id,
                f"{len(daftar_sesi)} sesi dari file masuk riwayat (stack). {id_baru} ID soal ditambahkan ke set "
                "agar tidak muncul lagi.",
            )
            st.rerun()   # agar sidebar dan tab lain langsung memakai riwayat baru


# ---------- tab Mulai Kuis ----------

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
        st.caption("Soal berbahasa Inggris sesuai sumber (Open Trivia DB).")
        # Fitur 11: mode tantangan waktu
        mode_waktu = st.toggle("⏱ Mode tantangan waktu", key="pakai_tantangan",
                               help="Setiap soal punya batas waktu. Jawaban benar dapat "
                                    f"{tantangan.POIN_DASAR} poin + bonus hingga {tantangan.BONUS_MAKS} "
                                    "poin untuk jawaban cepat.")
        batas_waktu = None
        if mode_waktu:
            batas_waktu = st.select_slider("Batas waktu per soal (detik)", tantangan.PILIHAN_BATAS,
                                           value=tantangan.BATAS_BAWAAN, key="batas_waktu")
            st.caption(f"Benar = {tantangan.POIN_DASAR} poin + bonus kecepatan (maks. {tantangan.BONUS_MAKS}). "
                       "Waktu habis = dicatat dilewati, 0 poin.")

    kategori_id = nama_ke_id[kategori]
    if kategori_id:
        try:
            tersedia = _jumlah_tersedia(kategori_id)[kesulitan]
            st.caption(f"Tersedia {tersedia} soal untuk kategori dan kesulitan ini.")
            if jumlah > tersedia:
                st.warning("Jumlah soal melebihi yang tersedia. Kurangi jumlah soal.")
        except data.OpenTDBError as e:
            st.caption(f"Jumlah soal tersedia tidak bisa dicek: {e}")

    _tampilkan_unggah()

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

        # Fitur 4: buang soal yang sudah pernah muncul (cek set) sebelum masuk antrean
        soal_baru, dibuang = antrean.saring_soal_baru(soal, _id_terlihat())
        if not soal_baru:
            st.error("Semua soal yang diambil sudah pernah muncul. Ganti kategori atau kesulitan, lalu coba lagi.")
            return

        st.session_state.pengaturan = {
            "nama": nama.strip(),
            "kategori": kategori,
            "kesulitan": kesulitan,
            "jenis": jenis,
            "jumlah": jumlah,
            "tantangan": mode_waktu,
            "batas_waktu": batas_waktu,
        }
        _mulai_sesi(soal_baru)
        if dibuang:
            st.info(f"{dibuang} soal dibuang karena sudah pernah muncul.")
        st.success(f"{len(soal_baru)} soal masuk antrean. Buka tab Kerjakan Soal untuk mulai.")

    if st.session_state.get("soal"):
        st.markdown("**Soal di sesi ini**")
        tabel = pd.DataFrame(st.session_state.soal)[["kategori", "kesulitan", "jenis", "soal"]]
        st.dataframe(tabel, width="stretch", hide_index=True)
        st.caption(f"Soal yang sudah pernah muncul (set): {len(_id_terlihat())} ID")


# ---------- tab Kerjakan Soal ----------

def tampilkan_kerjakan_soal():
    if "antrean" not in st.session_state:
        st.info("Belum ada kuis. Atur dan mulai kuis di tab Mulai Kuis.")
        return

    skor, selesai, total = ringkasan_skor()
    item = st.session_state.item_aktif
    umpan_balik = st.session_state.umpan_balik

    if item is None:
        _tampilkan_selesai(skor, total)
        return

    if not st.session_state.get("tantangan_siap", True):
        batas = _batas_waktu()
        st.info(f"⏱ Mode tantangan waktu: {total} soal, {batas} detik per soal. Jawaban benar dapat "
                f"{tantangan.POIN_DASAR} poin + bonus hingga {tantangan.BONUS_MAKS} poin jika dijawab cepat. "
                "Hitung mundur dimulai saat tombol di bawah ditekan.")
        st.button("⏱ Mulai tantangan", type="primary", on_click=_mulai_tantangan)
        return

    sisa = len(st.session_state.antrean)
    nomor = selesai + (0 if umpan_balik else 1)
    st.markdown(f"**Soal {nomor} dari {total}** · sisa antrean: {sisa}"
                + (f" · ⏱ poin: {ringkasan_poin()}" if mode_tantangan() else ""))
    st.progress(selesai / total)
    if mode_tantangan() and umpan_balik is None:
        _hitung_mundur()

    soal = item["soal"]
    label_kesulitan = {"easy": "Mudah", "medium": "Sedang", "hard": "Sulit"}
    st.caption(f"📂 {soal['kategori']}  ·  🎯 {label_kesulitan.get(soal['kesulitan'], soal['kesulitan'])}"
               + ("  ·  ⟳ pernah dilewati" if item["dilewati"] else ""))
    with st.container(border=True):
        st.markdown(f"#### {soal['soal']}")

    huruf = "ABCD"
    pilihan = st.session_state.urutan_pilihan
    kunci_radio = f"pilih_{soal['id']}_{item['dilewati']}"
    st.radio(
        "Pilih jawaban",
        pilihan,
        index=None,
        key=kunci_radio,
        format_func=lambda p: f"{huruf[pilihan.index(p)]}. {p}",
        disabled=umpan_balik is not None,
        label_visibility="collapsed",
    )

    if umpan_balik is None:
        a, b, c = st.columns([1, 1, 4])
        a.button("Jawab", type="primary", on_click=_jawab, args=(kunci_radio,), width="stretch")
        b.button("Lewati ⟳", on_click=_lewati, width="stretch")
        c.caption("Soal yang dilewati masuk lagi ke belakang antrean. "
                  "Jika dilewati lagi, dicatat sebagai dilewati."
                  + (" Waktu dihitung ulang saat soal muncul lagi." if mode_tantangan() else ""))
        if st.session_state.pop("peringatan", None):
            st.warning("Pilih salah satu jawaban dulu.")
        return

    with st.container(border=True):
        if umpan_balik.get("habis_waktu"):
            st.warning("⏱ Waktu habis! Soal dicatat sebagai dilewati (0 poin).")
            st.write(f"Jawaban benar: **{umpan_balik['jawaban_benar']}**")
        elif umpan_balik["status"] == "benar":
            st.success("✓ Jawaban kamu benar")
        else:
            st.error("✗ Jawaban kamu salah")
            st.write(f"Jawaban benar: **{umpan_balik['jawaban_benar']}**")
        if "poin" in umpan_balik and not umpan_balik.get("habis_waktu"):
            st.caption(f"⏱ Dijawab dalam {umpan_balik['lama_jawab']} detik · "
                       + (f"+{umpan_balik['poin']} poin ({umpan_balik['poin_dasar']} + bonus {umpan_balik['bonus']})"
                          if umpan_balik["status"] == "benar" else "0 poin"))
        label = "Soal berikutnya →" if not st.session_state.antrean.kosong() else "Lihat hasil →"
        st.button(label, type="primary", on_click=_ambil_soal_berikutnya)
        if umpan_balik["status"] == "salah":
            ui_tutor.kotak_penjelasan(umpan_balik, f"ai_{umpan_balik['id']}")


def _tampilkan_selesai(skor, total):
    jawaban = st.session_state.jawaban
    salah = sum(1 for j in jawaban if j["status"] == "salah")
    dilewati = sum(1 for j in jawaban if j["status"] == "dilewati")
    st.success(f"Kuis selesai! Skor kamu {skor} dari {total}.")
    a, b, c = st.columns(3)
    a.metric("Benar", skor)
    b.metric("Salah", salah)
    c.metric("Dilewati", dilewati)
    kolom = ["kategori", "soal", "jawaban_pengguna", "jawaban_benar", "status"]
    if st.session_state.pengaturan.get("tantangan"):
        tampilkan_ringkasan_tantangan(jawaban, total)
        kolom += ["lama_jawab", "poin"]
    tabel = pd.DataFrame(jawaban)[kolom]
    st.dataframe(tabel, width="stretch", hide_index=True)
    st.caption("Sesi ini sudah disimpan ke riwayat (stack). Statistik dan pencarian soal ada di "
               "tab Hasil & Visualisasi. Mulai kuis baru di tab Mulai Kuis.")


def tampilkan_ringkasan_tantangan(jawaban, total_soal):
    """Fitur 11: empat angka ringkasan mode tantangan waktu (dipakai juga di tab Hasil)."""
    r = tantangan.ringkasan(jawaban, total_soal)
    a, b, c, d = st.columns(4)
    a.metric("Poin tantangan", f"{r['poin']}/{r['poin_maks']}")
    b.metric("Bonus kecepatan", f"+{r['bonus']}")
    c.metric("Rata-rata waktu jawab", "-" if r["rata_waktu"] is None else f"{r['rata_waktu']} dtk")
    d.metric("Habis waktu", r["habis_waktu"])


def daftar_cache():
    """(judul, cache) untuk sidebar Statistik Cache."""
    return [("Data API", cache_api()), ("Penjelasan AI", ui_tutor.cache_ai())]
