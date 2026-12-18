"""Bagian Raffiel: logika mode tantangan waktu (fitur 11, fitur tambahan).

- Setiap soal punya batas waktu (detik). Waktu dihitung dari soal tampil sampai tombol Jawab ditekan.
- Jawaban benar mendapat POIN_DASAR ditambah bonus kecepatan. Bonus sebanding dengan sisa waktu:
  dijawab seketika = BONUS_MAKS, dijawab tepat di batas waktu = 0.
- Jawaban salah dan soal yang dilewati mendapat 0 poin.
- Jika waktu habis sebelum menjawab, soal dicatat "dilewati" dengan tanda habis_waktu = True
  dan tidak masuk antrean lagi.
"""

import time

POIN_DASAR = 10
BONUS_MAKS = 10
PILIHAN_BATAS = (10, 15, 20, 30, 45, 60)   # pilihan batas waktu per soal (detik)
BATAS_BAWAAN = 20




def sekarang():
    """Waktu saat ini dalam detik (dipisah agar mudah diganti di tes)."""
    return time.time()


def sisa_waktu(mulai, batas, waktu=None):
    """Sisa waktu (detik, tidak pernah negatif) untuk soal yang mulai tampil pada `mulai`."""
    waktu = sekarang() if waktu is None else waktu
    return max(0.0, batas - (waktu - mulai))


def waktu_habis(mulai, batas, waktu=None):
    return sisa_waktu(mulai, batas, waktu) <= 0


def hitung_bonus(lama_jawab, batas):
    """Bonus kecepatan 0..BONUS_MAKS, dibulatkan ke bilangan bulat terdekat."""
    if batas <= 0 or lama_jawab >= batas:
        return 0
    sisa = batas - max(0.0, lama_jawab)
    return int(BONUS_MAKS * sisa / batas + 0.5)


def hitung_poin(status, lama_jawab, batas):
    """Poin satu soal: dict {"poin_dasar", "bonus", "poin"}. Hanya jawaban benar yang dapat poin."""
    if status != "benar":
        return {"poin_dasar": 0, "bonus": 0, "poin": 0}
    bonus = hitung_bonus(lama_jawab, batas)
    return {"poin_dasar": POIN_DASAR, "bonus": bonus, "poin": POIN_DASAR + bonus}


def total_poin(jawaban):
    """Jumlah poin dari list catatan jawaban (soal tanpa poin dihitung 0)."""
    return sum(j.get("poin") or 0 for j in jawaban)


def ringkasan(jawaban, total_soal):
    """Ringkasan satu sesi tantangan untuk ditampilkan dan diekspor."""
    waktu = [j["lama_jawab"] for j in jawaban if j.get("lama_jawab") is not None and not j.get("habis_waktu")]
    return {
        "poin": total_poin(jawaban),
        "poin_maks": total_soal * (POIN_DASAR + BONUS_MAKS),
        "bonus": sum(j.get("bonus") or 0 for j in jawaban),
        "rata_waktu": round(sum(waktu) / len(waktu), 1) if waktu else None,
        "tercepat": round(min(waktu), 1) if waktu else None,
        "habis_waktu": sum(1 for j in jawaban if j.get("habis_waktu")),
    }
