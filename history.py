"""Bagian Raffiel: riwayat sesi dengan stack (fitur 6).

- Setiap sesi yang selesai di-push ke stack riwayat (list Python: append = push, pop = pop).
- "Lihat sesi sebelumnya" (undo) mem-pop sesi teratas ke stack redo, sehingga sesi di bawahnya
  yang tampil. "Redo" mem-pop dari stack redo dan mem-push-nya kembali ke riwayat.
- Sesi baru yang di-push mengosongkan stack redo (seperti undo/redo di editor teks).
"""

from datetime import datetime

import tantangan



def buat_sesi(nomor, pengaturan, jawaban, total_soal, waktu=None):
    """Satu catatan sesi (dictionary) yang disimpan di stack dan ikut diekspor ke JSON."""
    skor = sum(1 for j in jawaban if j["status"] == "benar")
    return {
        "nomor": nomor,
        "nama": pengaturan.get("nama", ""),
        "waktu": (waktu or datetime.now()).isoformat(timespec="seconds"),
        "pengaturan": dict(pengaturan),
        "skor": skor,
        "total": total_soal,
        "persen": round(100 * skor / total_soal, 1) if total_soal else 0.0,
        # fitur 11: total poin hanya untuk sesi mode tantangan waktu, None untuk sesi biasa
        "poin": tantangan.total_poin(jawaban) if pengaturan.get("tantangan") else None,
        "jawaban": list(jawaban),
    }


class RiwayatSesi:
    """Dua stack: _riwayat (sesi yang terlihat) dan _redo (sesi yang di-undo)."""

    def __init__(self, daftar_sesi=()):
        self._riwayat = list(daftar_sesi)
        self._redo = []

    def __len__(self):
        """Jumlah semua sesi yang tersimpan (termasuk yang sedang di-undo)."""
        return len(self._riwayat) + len(self._redo)

    def push(self, sesi):
        self._riwayat.append(sesi)
        self._redo.clear()

    def puncak(self):
        """Sesi teratas (yang sedang ditampilkan), atau None jika stack kosong."""
        return self._riwayat[-1] if self._riwayat else None

    def bisa_undo(self):
        return len(self._riwayat) > 1   # sesi paling bawah tidak bisa di-undo lagi

    def bisa_redo(self):
        return bool(self._redo)

    def undo(self):
        """Pop sesi teratas ke stack redo, lalu kembalikan sesi yang kini di puncak."""
        if not self.bisa_undo():
            raise IndexError("Tidak ada sesi sebelumnya.")
        self._redo.append(self._riwayat.pop())
        return self.puncak()

    def redo(self):
        """Pop dari stack redo dan push kembali ke riwayat."""
        if not self._redo:
            raise IndexError("Tidak ada sesi untuk di-redo.")
        self._riwayat.append(self._redo.pop())
        return self.puncak()

    def semua(self):
        """Semua sesi dari yang terlama, termasuk yang sedang di-undo (untuk tabel dan ekspor)."""
        return self._riwayat + self._redo[::-1]

    def nomor_berikutnya(self):
        return max((s["nomor"] for s in self.semua()), default=0) + 1
