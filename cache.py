"""Bagian Raffiel: cache hash table dengan statistik hit/miss (fitur 7).

Dictionary Python adalah hash table: kunci di-hash untuk menentukan posisinya, sehingga
put dan get rata-rata O(1). Cache dipakai untuk:
- data Open Trivia DB (daftar kategori, jumlah soal per kategori), agar tidak melanggar
  batas satu permintaan per 5 detik;
- penjelasan Gemini per soal (fitur 9), agar soal yang sama tidak dikirim ulang ke AI.
"""

import time


class CacheHash:
    """Hash table kunci -> nilai, dengan masa berlaku (TTL) opsional dan hitungan hit/miss."""

    def __init__(self, ttl_detik=None, jam=time.monotonic):
        self._data = {}             # kunci -> (nilai, waktu_simpan)
        self.ttl = ttl_detik
        self._jam = jam
        self.hit = 0
        self.miss = 0

    def __len__(self):
        return len(self._data)

    def __contains__(self, kunci):
        return self._masih_berlaku(kunci)

    def _masih_berlaku(self, kunci):
        if kunci not in self._data:
            return False
        if self.ttl is not None and self._jam() - self._data[kunci][1] > self.ttl:
            del self._data[kunci]   # kedaluwarsa: hapus agar diambil ulang
            return False
        return True

    def put(self, kunci, nilai):
        self._data[kunci] = (nilai, self._jam())

    def get(self, kunci, bawaan=None):
        """Nilai untuk kunci (hit), atau bawaan jika tidak ada/kedaluwarsa (miss)."""
        if self._masih_berlaku(kunci):
            self.hit += 1
            return self._data[kunci][0]
        self.miss += 1
        return bawaan

    def ambil_atau_hitung(self, kunci, fungsi):
        """Jika kunci ada: kembalikan dari cache. Jika tidak: panggil fungsi(), simpan, kembalikan.

        Jika fungsi melempar error, tidak ada yang disimpan (permintaan gagal tidak di-cache).
        """
        if self._masih_berlaku(kunci):
            self.hit += 1
            return self._data[kunci][0]
        self.miss += 1
        nilai = fungsi()
        self.put(kunci, nilai)
        return nilai

    def hapus(self, kunci):
        self._data.pop(kunci, None)

    def kosongkan(self):
        self._data.clear()
        self.hit = self.miss = 0

    def statistik(self):
        total = self.hit + self.miss
        return {
            "isi": len(self._data),
            "hit": self.hit,
            "miss": self.miss,
            "rasio_hit": round(100 * self.hit / total, 1) if total else 0.0,
        }
