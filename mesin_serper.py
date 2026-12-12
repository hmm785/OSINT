import os
import requests
from groq import Groq

def upload_gambar_sementara(file_bytes, nama_file):
    """Mengunggah foto sementara agar mendapat URL publik untuk dipindai Google Lens."""
    res = requests.post(
        "https://catbox.moe",
        data={"reqtype": "fileupload"},
        files={"fileToUpload": (nama_file, file_bytes)},
        timeout=20
    )
    if res.status_code == 200 and res.text.startswith("http"):
        return res.text.strip()
    raise ValueError("Gagal mengunggah gambar sementara untuk pemindaian.")

def cari_foto_serper(image_url, serper_key):
    """Mencari kecocokan foto di internet menggunakan Serper Google Lens API."""
    res = requests.post(
        "https://serper.dev",
        headers={
            "X-API-KEY": serper_key,
            "Content-Type": "application/json"
        },
        json={"url": image_url},
        timeout=15
    )
    if res.status_code != 200:
        raise ValueError(f"Serper Lens Error ({res.status_code}): {res.text}")
    
    data = res.json()
    hasil_cocok = []
    for item in data.get("organic", [])[:8]:
        hasil_cocok.append({
            "judul": item.get("title", "Tanpa Judul"),
            "link": item.get("link", ""),
            "sumber": item.get("source", "")
        })
    return hasil_cocok

def cari_info_nama_serper(nama_lengkap, serper_key):
    """Mencari informasi publik tentang nama di Google Search via Serper."""
    res = requests.post(
        "https://serper.dev",
        headers={
            "X-API-KEY": serper_key,
            "Content-Type": "application/json"
        },
        json={"q": nama_lengkap, "gl": "id", "hl": "id"},
        timeout=15
    )
    if res.status_code != 200:
        return []
    
    data = res.json()
    hasil_web = []
    for item in data.get("organic", [])[:8]:
        hasil_web.append({
            "judul": item.get("title", ""),
            "link": item.get("link", ""),
            "cuplikan": item.get("snippet", "")
        })
    return hasil_web

def rangkum_profil_publik(nama, daftar_web, daftar_sosmed, groq_key):
    """Merangkum semua temuan publik menjadi laporan profil rapi."""
    if not daftar_web and not daftar_sosmed:
        return "Tidak ditemukan cukup informasi publik untuk dirangkum."

    client = Groq(api_key=groq_key, timeout=15.0)
    teks_data = f"Nama: {nama}\n\nAkun Sosmed Ditemukan:\n"
    for s in daftar_sosmed:
        teks_data += f"- {s['platform']}: {s['url']}\n"
    
    teks_data += "\nHasil Pencarian Web Publik:\n"
    for w in daftar_web:
        teks_data += f"- {w['judul']} ({w['link']}): {w['cuplikan']}\n"

    prompt = f"""
    Susun ringkasan profil publik berdasarkan data hasil pencarian terbuka (OSINT) berikut dalam Bahasa Indonesia.
    Jangan mengarang fakta di luar data yang diberikan. Buat singkat, objektif, dan terstruktur dengan poin-poin:
    - **Ringkasan Identitas Publik:**
    - **Jejak Media Sosial & Platform:**
    - **Sorotan Informasi Web:**

    Data:
    {teks_data[:12000]}
    """
    chat = client.chat.completions.create(
        messages=[{"role": "user", "content": prompt}],
        model="openai/gpt-oss-120b",
    )
    pilihan = next(iter(chat.choices))
    return pilihan.message.content
