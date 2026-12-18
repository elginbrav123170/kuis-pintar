"""Bagian Elgin: ekspor Excel/JSON dan impor riwayat JSON (fitur 10).

- Excel (.xlsx) berisi dua sheet: "Soal" (semua soal yang dikerjakan) dan
  "Ringkasan Kategori" (statistik per kategori, terlemah dulu). Dibuat dengan Pandas + OpenPyXL.
- JSON berisi seluruh riwayat sesi dan bisa diunggah lagi di tab Mulai Kuis untuk melanjutkan progres.
- Fitur 11: jika ada sesi mode tantangan waktu, sheet "Soal" mendapat kolom waktu jawab dan poin.
"""


import io
import json
from datetime import datetime


import pandas as pd

import sorting
import statistik

VERSI_FORMAT = 1
KOLOM_JAWABAN = ("id", "kategori", "kesulitan", "soal", "jawaban_benar", "status")
STATUS_SAH = {"benar", "salah", "dilewati"}

KOLOM_SOAL = {
    "sesi": "Sesi", "nama": "Pemain", "waktu": "Waktu", "kategori": "Kategori", "kesulitan": "Kesulitan",
    "soal": "Soal", "jawaban_pengguna": "Jawaban pengguna", "jawaban_benar": "Jawaban benar", "status": "Status",
}
KOLOM_TANTANGAN = {"lama_jawab": "Waktu jawab (dtk)", "bonus": "Bonus", "poin": "Poin"}
KOLOM_RINGKASAN = {"kategori": "Kategori", "benar": "Benar", "salah": "Salah", "dilewati": "Dilewati",
                   "total": "Total", "akurasi": "Akurasi %"}


def tabel_soal(daftar_sesi):
    """Sheet 1: satu baris per soal dari semua sesi (plus kolom poin jika ada sesi tantangan waktu)."""
    baris = [{"sesi": s["nomor"], "nama": s["nama"], "waktu": s["waktu"].replace("T", " "), **j}
             for s in daftar_sesi for j in s["jawaban"]]
    kolom = dict(KOLOM_SOAL)
    if any(s.get("poin") is not None for s in daftar_sesi):
        kolom.update(KOLOM_TANTANGAN)
    return pd.DataFrame(baris, columns=list(kolom)).rename(columns=kolom)





def tabel_ringkasan(daftar_sesi):
    """Sheet 2: statistik per kategori dari semua sesi, terlemah dulu (merge sort)."""
    semua = [j for s in daftar_sesi for j in s["jawaban"]]
    peringkat = sorting.peringkat_kategori(statistik.statistik_per(semua, "kategori"))
    return pd.DataFrame(peringkat, columns=list(KOLOM_RINGKASAN)).rename(columns=KOLOM_RINGKASAN)


def ke_excel(daftar_sesi):
    """File Excel dalam bentuk bytes (untuk st.download_button)."""
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        for nama_sheet, df in (("Soal", tabel_soal(daftar_sesi)), ("Ringkasan Kategori", tabel_ringkasan(daftar_sesi))):
            df.to_excel(writer, sheet_name=nama_sheet, index=False)
            lembar = writer.sheets[nama_sheet]
            for i, kolom in enumerate(df.columns):
                panjang = max([len(str(kolom))] + [len(str(v)) for v in df[kolom]])
                lembar.column_dimensions[lembar.cell(row=1, column=i + 1).column_letter].width = min(60, panjang + 2)
    return buffer.getvalue()


def ke_json(daftar_sesi, waktu=None):
    """File JSON riwayat dalam bentuk bytes (UTF-8)."""
    isi = {
        "aplikasi": "Kuis Pintar",
        "versi": VERSI_FORMAT,
        "diekspor": (waktu or datetime.now()).isoformat(timespec="seconds"),
        "sesi": list(daftar_sesi),
    }
    return json.dumps(isi, ensure_ascii=False, indent=2).encode("utf-8")


def dari_json(isi_file):
    """Membaca file riwayat JSON hasil ke_json. Mengembalikan list sesi.

    Melempar ValueError berpesan Bahasa Indonesia jika file rusak atau bukan riwayat Kuis Pintar.
    """
    try:
        isi = json.loads(isi_file.decode("utf-8") if isinstance(isi_file, bytes) else isi_file)
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        raise ValueError("File bukan JSON yang valid.") from e
    if not isinstance(isi, dict) or isi.get("aplikasi") != "Kuis Pintar" or not isinstance(isi.get("sesi"), list):
        raise ValueError("File ini bukan riwayat Kuis Pintar. Unggah file JSON dari tab Ekspor.")
    if isi.get("versi") != VERSI_FORMAT:
        raise ValueError(f"Versi file riwayat tidak dikenal: {isi.get('versi')}.")


    daftar = []
    for n, sesi in enumerate(isi["sesi"], start=1):
        if not isinstance(sesi, dict) or not isinstance(sesi.get("jawaban"), list):
            raise ValueError(f"Sesi ke-{n} di file rusak (tidak ada daftar jawaban).")
        for j in sesi["jawaban"]:
            if not isinstance(j, dict) or any(k not in j for k in KOLOM_JAWABAN) or j["status"] not in STATUS_SAH:
                raise ValueError(f"Sesi ke-{n} berisi jawaban yang tidak lengkap.")
        skor = sum(1 for j in sesi["jawaban"] if j["status"] == "benar")
        total = sesi.get("total") or len(sesi["jawaban"])
        daftar.append({
            "nomor": sesi.get("nomor", n),
            "nama": str(sesi.get("nama", "")),
            "waktu": str(sesi.get("waktu", "")),
            "pengaturan": sesi.get("pengaturan") or {},
            "skor": skor,
            "total": total,
            "persen": round(100 * skor / total, 1) if total else 0.0,
            "poin": sesi.get("poin") if isinstance(sesi.get("poin"), (int, float)) else None,
            "jawaban": [{"jenis": "multiple", "pilihan": [], "jawaban_pengguna": None, **j} for j in sesi["jawaban"]],
        })
    return daftar


def id_soal(daftar_sesi):
    """Set ID soal dari riwayat, untuk dimasukkan ke set anti soal berulang (fitur 4)."""
    return {j["id"] for s in daftar_sesi for j in s["jawaban"]}
