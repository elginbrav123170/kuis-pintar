"""Bagian Raffiel: cache hash table dengan statistik hit/miss (fitur 7).

Dictionary Python adalah hash table: kunci di-hash untuk menentukan posisinya, sehingga
put dan get rata-rata O(1). Cache dipakai untuk:
- data Open Trivia DB (daftar kategori, jumlah soal per kategori), agar tidak melanggar
  batas satu permintaan per 5 detik;
- penjelasan Gemini per soal (fitur 9), agar soal yang sama tidak dikirim ulang ke AI.

Isi cache juga disimpan ke file .json di folder cache/ (misalnya cache/api.json), lalu dimuat
lagi saat aplikasi dijalankan ulang. Entri yang sudah kedaluwarsa (TTL) dibuang saat dimuat.
Statistik hit/miss hanya dihitung selama aplikasi berjalan dan tidak ikut disimpan.
"""


import json
import os
import time

FOLDER_CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cache")


def path_cache(nama):
    """Lokasi file cache, misalnya path_cache("api") -> <folder proyek>/cache/api.json."""
    return os.path.join(FOLDER_CACHE, f"{nama}.json")


def _ke_json(kunci):
    return list(kunci) if isinstance(kunci, tuple) else kunci


def _dari_json(kunci):
    # JSON tidak punya tuple: kunci tuple disimpan sebagai list, lalu dikembalikan jadi tuple
    return tuple(kunci) if isinstance(kunci, list) else kunci


class CacheHash:
    """Hash table kunci -> nilai, dengan masa berlaku (TTL) opsional dan hitungan hit/miss.

    berkas: path file .json untuk menyimpan isi cache. None = hanya di memori.
    Kunci boleh str atau tuple; nilai harus bisa diubah ke JSON (str, angka, list, dict).
    """

    def __init__(self, ttl_detik=None, berkas=None, jam=time.time):
        self._data = {}             # kunci -> (nilai, waktu_simpan dalam detik epoch)
        self.ttl = ttl_detik
        self.berkas = berkas
        self._jam = jam
        self.hit = 0
        self.miss = 0
        self.muat()

    def __len__(self):
        return len(self._data)

    def __contains__(self, kunci):
        return self._masih_berlaku(kunci)

    def _kedaluwarsa(self, waktu_simpan):
        return self.ttl is not None and self._jam() - waktu_simpan > self.ttl

    def _masih_berlaku(self, kunci):
        if kunci not in self._data:
            return False
        if self._kedaluwarsa(self._data[kunci][1]):
            del self._data[kunci]   # kedaluwarsa: hapus agar diambil ulang
            self.simpan()
            return False
        return True

    # ---------- simpan dan muat file .json ----------

    def simpan(self):
        """Menulis seluruh isi cache ke file .json (tulis ke file sementara dulu agar tidak rusak)."""
        if not self.berkas:
            return
        os.makedirs(os.path.dirname(self.berkas) or ".", exist_ok=True)
        isi = [{"kunci": _ke_json(k), "nilai": nilai, "waktu": waktu} for k, (nilai, waktu) in self._data.items()]
        sementara = self.berkas + ".tmp"
        with open(sementara, "w", encoding="utf-8") as f:
            json.dump(isi, f, ensure_ascii=False, indent=2)
        os.replace(sementara, self.berkas)

    def muat(self):
        """Membaca file .json jika ada. File rusak diabaikan (cache mulai kosong)."""
        if not self.berkas or not os.path.exists(self.berkas):
            return
        try:
            with open(self.berkas, encoding="utf-8") as f:
                isi = json.load(f)
            data = {_dari_json(e["kunci"]): (e["nilai"], float(e["waktu"])) for e in isi}
        except (OSError, ValueError, TypeError, KeyError):
            return
        self._data = {k: v for k, v in data.items() if not self._kedaluwarsa(v[1])}

    # ---------- operasi hash table ----------

    def put(self, kunci, nilai):
        self._data[kunci] = (nilai, self._jam())
        self.simpan()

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
        if self._data.pop(kunci, None) is not None:
            self.simpan()

    def kosongkan(self):
        self._data.clear()
        self.hit = self.miss = 0
        self.simpan()

    def statistik(self):
        total = self.hit + self.miss
        return {
            "isi": len(self._data),
            "hit": self.hit,
            "miss": self.miss,
            "rasio_hit": round(100 * self.hit / total, 1) if total else 0.0,
        }
