"""Bagian Raffiel: antrean soal untuk fitur 3 (mengerjakan kuis) dan fitur 4 (anti soal berulang).

- Queue (collections.deque): soal disajikan dari depan, soal yang dilewati masuk lagi ke belakang.
- Set: ID soal yang sudah pernah muncul, dicek sebelum soal masuk antrean.
- Fisher-Yates shuffle: mengacak urutan pilihan jawaban.
"""

import random
from collections import deque

BATAS_LEWATI = 1  # soal boleh dilewati sekali; dilewati lagi = dicatat "dilewati"



def acak_fisher_yates(daftar, rng=random):
    """Mengembalikan salinan daftar yang diacak dengan algoritma Fisher-Yates.

    Dari indeks terakhir mundur ke 1: tukar elemen i dengan elemen acak j (0 <= j <= i).
    """
    hasil = list(daftar)
    for i in range(len(hasil) - 1, 0, -1):
        j = rng.randint(0, i)
        hasil[i], hasil[j] = hasil[j], hasil[i]
    return hasil


def susun_pilihan(soal, rng=random):
    """Urutan pilihan yang ditampilkan.

    Pilihan ganda diacak dengan Fisher-Yates. Benar/Salah selalu "True" lalu "False"
    agar tombolnya konsisten.
    """
    if soal["jenis"] == "boolean":
        return ["True", "False"]
    return acak_fisher_yates(soal["pilihan"], rng)


def saring_soal_baru(daftar_soal, id_terlihat):
    """Membuang soal yang ID-nya sudah ada di set id_terlihat (atau ganda dalam satu batch).

    Soal yang lolos langsung dicatat ke id_terlihat. Mengembalikan (soal_baru, jumlah_dibuang).
    """
    baru = []
    for soal in daftar_soal:
        if soal["id"] in id_terlihat:   # cek keanggotaan set: O(1)
            continue
        id_terlihat.add(soal["id"])
        baru.append(soal)
    return baru, len(daftar_soal) - len(baru)


class AntreanSoal:
    """Queue soal berbasis deque. Setiap soal disimpan bersama jumlah berapa kali dilewati."""

    def __init__(self, daftar_soal=()):
        self._antrean = deque({"soal": s, "dilewati": 0} for s in daftar_soal)

    def __len__(self):
        return len(self._antrean)

    def kosong(self):
        return not self._antrean

    def enqueue(self, soal, dilewati=0):
        self._antrean.append({"soal": soal, "dilewati": dilewati})

    def dequeue(self):
        """Mengambil soal dari depan antrean: dict {"soal", "dilewati"}."""
        if not self._antrean:
            raise IndexError("Antrean soal kosong.")
        return self._antrean.popleft()

    def lewati(self, item):
        """Soal yang dilewati masuk ke belakang antrean jika belum melewati BATAS_LEWATI.

        Mengembalikan True jika soal masuk antrean lagi, False jika sudah final dilewati.
        """
        if item["dilewati"] < BATAS_LEWATI:
            self.enqueue(item["soal"], item["dilewati"] + 1)
            return True
        return False
