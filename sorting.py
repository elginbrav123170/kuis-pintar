"""Bagian Raffiel: merge sort (fitur 5: peringkat kategori, fitur 6: urutan riwayat sesi)."""


def merge_sort(daftar, kunci=lambda x: x, menurun=False):
    """Mengurutkan list dengan merge sort dan mengembalikan list baru (stabil).

    kunci: fungsi yang mengambil nilai pembanding dari setiap elemen.
    menurun: True untuk urutan dari besar ke kecil.
    """
    if len(daftar) <= 1:
        return list(daftar)
    tengah = len(daftar) // 2
    kiri = merge_sort(daftar[:tengah], kunci, menurun)
    kanan = merge_sort(daftar[tengah:], kunci, menurun)
    return _gabung(kiri, kanan, kunci, menurun)






def _gabung(kiri, kanan, kunci, menurun):
    hasil = []
    i = j = 0
    while i < len(kiri) and j < len(kanan):
        a, b = kunci(kiri[i]), kunci(kanan[j])
        # ambil dari kiri saat sama agar stabil
        if (a >= b) if menurun else (a <= b):
            hasil.append(kiri[i])
            i += 1
        else:
            hasil.append(kanan[j])
            j += 1
    hasil.extend(kiri[i:])
    hasil.extend(kanan[j:])
    return hasil


def peringkat_kategori(statistik_kategori):
    """Kategori dari akurasi terendah (paling lemah); jika sama, yang soalnya lebih banyak dulu."""
    urut_total = merge_sort(statistik_kategori, kunci=lambda b: b["total"], menurun=True)
    return merge_sort(urut_total, kunci=lambda b: b["akurasi"])





URUTAN_SESI = {
    "Terbaru": (lambda s: s["waktu"], True),
    "Terlama": (lambda s: s["waktu"], False),
    "Skor tertinggi": (lambda s: s["persen"], True),
    "Skor terendah": (lambda s: s["persen"], False),
    # fitur 11: sesi tanpa mode tantangan (poin None) ditaruh paling bawah
    "Poin tantangan tertinggi": (lambda s: -1 if s.get("poin") is None else s["poin"], True),
}





def urutkan_sesi(daftar_sesi, cara="Terbaru"):
    """Fitur 6: mengurutkan riwayat sesi berdasarkan tanggal atau skor dengan merge sort."""
    kunci, menurun = URUTAN_SESI[cara]
    return merge_sort(daftar_sesi, kunci=kunci, menurun=menurun)
