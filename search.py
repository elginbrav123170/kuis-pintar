"""Bagian Raffiel: linear search soal di riwayat (fitur 6)."""

KOLOM_CARI = ("soal", "kategori")


def cari_soal(daftar_jawaban, kata_kunci, kolom=KOLOM_CARI):
    """Linear search: periksa setiap catatan satu per satu, O(n).



    Cocok jika kata_kunci (tanpa membedakan huruf besar/kecil) ada di salah satu kolom.
    Kata kunci kosong mengembalikan semua catatan.
    """
    kunci = kata_kunci.strip().lower()
    if not kunci:
        return list(daftar_jawaban)
    hasil = []
    for catatan in daftar_jawaban:
        for k in kolom:
            if kunci in str(catatan.get(k) or "").lower():
                hasil.append(catatan)
                break
    return hasil


def cari_di_riwayat(daftar_sesi, kata_kunci, kolom=KOLOM_CARI):
    """Mencari di semua sesi. Setiap hasil diberi nomor sesi asalnya."""
    hasil = []
    for sesi in daftar_sesi:
        for catatan in cari_soal(sesi["jawaban"], kata_kunci, kolom):
            hasil.append({"sesi": sesi["nomor"], **catatan})
    return hasil
