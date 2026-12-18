"""Bagian Raffiel: statistik benar/salah/dilewati per kategori dan per tingkat kesulitan (fitur 5).

Memakai Counter: satu Counter per kelompok, kuncinya status ("benar", "salah", "dilewati").
Akurasi = benar / semua soal di kelompok itu (soal dilewati ikut dihitung sebagai tidak benar).
"""

from collections import Counter

STATUS = ("benar", "salah", "dilewati")


def hitung_status(jawaban):
    """Counter jumlah benar, salah, dan dilewati dari list catatan jawaban."""
    c = Counter({s: 0 for s in STATUS})
    c.update(j["status"] for j in jawaban)
    return c




def akurasi(counter):
    """Persen benar (0-100, dibulatkan 1 desimal). 0 jika belum ada soal."""
    total = sum(counter[s] for s in STATUS)
    return round(100 * counter["benar"] / total, 1) if total else 0.0


def statistik_per(jawaban, kunci):
    """Statistik per kelompok, misalnya kunci="kategori" atau "kesulitan".

    Mengembalikan list of dict {kunci, benar, salah, dilewati, total, akurasi}, urut kemunculan.
    """
    per_kelompok = {}
    for j in jawaban:
        per_kelompok.setdefault(j[kunci], Counter({s: 0 for s in STATUS}))[j["status"]] += 1
    hasil = []
    for nama, c in per_kelompok.items():
        baris = {kunci: nama, **{s: c[s] for s in STATUS}}
        baris["total"] = sum(c[s] for s in STATUS)
        baris["akurasi"] = akurasi(c)
        hasil.append(baris)
    return hasil
