"""Bagian Elgin: soal dan sesi contoh untuk mengembangkan grafik sebelum data asli siap (fitur 8).

Dipakai oleh tes dan oleh pilihan "Tampilkan contoh" di tab Hasil & Visualisasi.
"""

from datetime import datetime

import data
import history


def _j(kategori, kesulitan, soal, benar, pengguna):
    status = "dilewati" if pengguna is None else ("benar" if pengguna == benar else "salah")
    return {"id": data.buat_id(soal), "kategori": kategori, "kesulitan": kesulitan,
            "jenis": "multiple", "soal": soal, "pilihan": [benar], "jawaban_benar": benar,
            "jawaban_pengguna": pengguna, "status": status}



JAWABAN_1 = [
    _j("Geography", "easy", "What is the capital of Australia?", "Canberra", "Sydney"),
    _j("Geography", "medium", "Which river is the longest in Africa?", "Nile", "Nile"),
    _j("History", "easy", "In which year did World War II end?", "1945", "1945"),
    _j("History", "hard", "Who was the first emperor of Rome?", "Augustus", None),
    _j("Science & Nature", "medium", "What is the chemical symbol for gold?", "Au", "Ag"),
]

JAWABAN_2 = [
    _j("Geography", "easy", "Which country has the most islands?", "Sweden", "Indonesia"),
    _j("History", "medium", "Which empire built Machu Picchu?", "Inca", "Inca"),
    _j("Science & Nature", "easy", "What planet is known as the Red Planet?", "Mars", "Mars"),
    _j("Science & Nature", "medium", "What gas do plants absorb?", "Carbon dioxide", "Carbon dioxide"),
    _j("Sports", "easy", "How many players are on a football team on the field?", "11", "11"),
]

JAWABAN_3 = [
    _j("Geography", "medium", "What is the smallest country in the world?", "Vatican City", "Vatican City"),
    _j("History", "easy", "Who was the first president of Indonesia?", "Sukarno", "Sukarno"),
    _j("Science & Nature", "hard", "What is the hardest natural substance?", "Diamond", "Diamond"),
    _j("Sports", "medium", "In which country were the first Olympic Games held?", "Greece", "Italy"),
    _j("Sports", "easy", "What sport is played at Wimbledon?", "Tennis", "Tennis"),
]


def sesi_contoh():
    """Tiga sesi contoh dengan skor naik: 2/5, 4/5, 4/5."""
    hasil = []
    for i, jawaban in enumerate((JAWABAN_1, JAWABAN_2, JAWABAN_3), start=1):
        pengaturan = {"nama": "Contoh", "kategori": "Semua kategori", "kesulitan": "Semua",
                      "jenis": "Pilihan ganda", "jumlah": len(jawaban)}
        hasil.append(history.buat_sesi(i, pengaturan, jawaban, len(jawaban), datetime(2026, 12, i, 19, 0)))
    return hasil
