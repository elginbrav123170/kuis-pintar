"""Bagian Elgin: Gemini untuk penjelasan soal yang dijawab salah (fitur 9).

Dokumentasi: https://ai.google.dev/gemini-api/docs
- AI hanya dipanggil untuk soal berstatus "salah" agar pemakaian token hemat.
- Setiap penjelasan disimpan di cache hash table (cache.CacheHash) dengan kunci
  (id soal, jawaban pengguna), sehingga soal yang sama tidak dikirim ulang ke Gemini.
"""


MODEL_BAWAAN = "gemini-3.8-flash"

INSTRUKSI_SISTEM = (
    "Kamu adalah tutor pengetahuan umum yang ramah untuk mahasiswa Indonesia. "
    "Jawab dalam Bahasa Indonesia yang jelas dan singkat (maksimal sekitar 150 kata), format Markdown."
)

LABEL_KESULITAN = {"easy": "mudah", "medium": "sedang", "hard": "sulit"}


class TutorError(Exception):
    """Error saat meminta penjelasan, pesannya siap ditampilkan ke pengguna."""


def buat_prompt(catatan):
    """Prompt berisi teks soal, kategori, kesulitan, pilihan, jawaban benar, dan jawaban pengguna."""
    pilihan = ", ".join(catatan["pilihan"])
    return (
        f"Soal ({catatan['kategori']}, tingkat {LABEL_KESULITAN.get(catatan['kesulitan'], catatan['kesulitan'])}):\n"
        f"{catatan['soal']}\n\n"
        f"Pilihan jawaban: {pilihan}\n"
        f"Jawaban benar: {catatan['jawaban_benar']}\n"
        f"Jawaban pengguna: {catatan['jawaban_pengguna']}\n\n"
        "Jelaskan dengan tiga bagian bertanda tebal:\n"
        "1. **Mengapa jawaban benar** — alasan jawaban yang benar itu benar.\n"
        "2. **Mengapa jawabanmu salah** — mengapa jawaban pengguna keliru.\n"
        "3. **Fakta tambahan** — satu fakta menarik yang berkaitan.\n"
        "Soal aslinya berbahasa Inggris; terjemahkan istilah penting bila perlu."
    )


def kunci_cache(catatan):
    return ("penjelasan", catatan["id"], catatan["jawaban_pengguna"])


def buat_klien(api_key):
    """Klien Google GenAI. Diimpor di sini agar modul lain dan tes tidak bergantung pada SDK."""
    if not api_key:
        raise TutorError("API key Gemini belum diisi. Salin .streamlit/secrets.toml.example menjadi "
                         ".streamlit/secrets.toml lalu isi GEMINI_API_KEY.")
    from google import genai

    return genai.Client(api_key=api_key)


def _panggil_gemini(klien, prompt, model):
    from google.genai import types

    respons = klien.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(system_instruction=INSTRUKSI_SISTEM, temperature=0.4),
    )
    return respons.text


def _pesan_error(e):
    kode = getattr(e, "code", None)
    if kode == 429:
        return "Kuota Gemini sedang habis atau terlalu banyak permintaan. Tunggu sebentar lalu coba lagi."
    if kode in (400, 401, 403):
        return "API key Gemini tidak valid atau tidak punya akses ke model ini. Periksa .streamlit/secrets.toml."
    if kode == 404:
        return "Model Gemini tidak ditemukan. Periksa GEMINI_MODEL di .streamlit/secrets.toml."
    if kode is not None and kode >= 500:
        return "Server Gemini sedang bermasalah. Coba lagi beberapa saat lagi."
    return f"Gagal meminta penjelasan dari Gemini: {e}"


def jelaskan(catatan, klien, cache, model=MODEL_BAWAAN, panggil=None):
    """Penjelasan Markdown untuk satu soal yang dijawab salah. Mengembalikan (teks, dari_cache).

    Melempar ValueError jika soal tidak berstatus salah, TutorError jika Gemini gagal.
    """
    if catatan.get("status") != "salah":
        raise ValueError("Tutor AI hanya menjelaskan soal yang dijawab salah.")
    kunci = kunci_cache(catatan)
    if kunci in cache:
        return cache.get(kunci), True
    cache.get(kunci)    # catat miss
    try:
        teks = (panggil or _panggil_gemini)(klien, buat_prompt(catatan), model)
    except TutorError:
        raise
    except Exception as e:   # error dari SDK atau jaringan
        raise TutorError(_pesan_error(e)) from e
    if not teks or not teks.strip():
        raise TutorError("Gemini tidak memberi jawaban. Coba lagi.")
    cache.put(kunci, teks)
    return teks, False


def soal_salah(daftar_jawaban):
    """Hanya soal berstatus "salah", tanpa duplikat (id + jawaban pengguna sama)."""
    terlihat = set()
    hasil = []
    for j in daftar_jawaban:
        k = kunci_cache(j)
        if j["status"] == "salah" and k not in terlihat:
            terlihat.add(k)
            hasil.append(j)
    return hasil
