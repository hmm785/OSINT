import requests
from groq import Groq

def upload_gambar_sementara(file_bytes, nama_file):
    """Mengunggah foto sementara ke server hosting gambar publik dengan URL anti-terpotong."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    }
    
    # Jalur 1: uguu.se/upload
    try:
        url_uguu = "https://uguu.se" + "/upload"
        res1 = requests.post(
            url_uguu,
            files={"files[]": (nama_file, file_bytes)},
            headers=headers,
            timeout=15
        )
        if res1.status_code == 200:
            data = res1.json()
            files = data.get("files", [])
            if files and files[0].get("url"):
                return files[0]["url"]
    except Exception:
        pass

    # Jalur 2: catbox.moe/user/api.php
    try:
        url_catbox = "https://catbox.moe" + "/user/api.php"
        res2 = requests.post(
            url_catbox,
            data={"reqtype": "fileupload"},
            files={"fileToUpload": (nama_file, file_bytes)},
            headers=headers,
            timeout=15
        )
        if res2.status_code == 200 and res2.text.strip().startswith("http"):
            return res2.text.strip()
    except Exception:
        pass

    # Jalur 3: tmpfiles.org/api/v1/upload
    try:
        url_tmp = "https://tmpfiles.org" + "/api/v1/upload"
        res3 = requests.post(
            url_tmp,
            files={"file": (nama_file, file_bytes)},
            headers=headers,
            timeout=15
        )
        if res3.status_code == 200:
            url_mentah = res3.json().get("data", {}).get("url", "")
            if url_mentah:
                return url_mentah.replace("tmpfiles.org/", "tmpfiles.org/dl/")
    except Exception:
        pass

    raise ValueError("Semua server hosting gambar sementara sedang sibuk. Coba beberapa detik lagi.")

def cari_foto_serper(image_url, serper_key):
    """Mencari kecocokan foto di internet menggunakan Serper Google Lens API."""
    if not serper_key:
        raise ValueError("SERPER_API_KEY belum dipasang di menu Secrets Streamlit Cloud!")
        
    url_lens = "https://" + "google." + "serper.dev/lens"
    res = requests.post(
        url_lens,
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
    for item in data.get("organic", [])[:10]:
        hasil_cocok.append({
            "judul": item.get("title", "Tanpa Judul"),
            "link": item.get("link", ""),
            "sumber": item.get("source", "")
        })
    return hasil_cocok

def cari_info_nama_serper(nama_lengkap, serper_key, username=""):
    """Mencari profil publik di media sosial & web secara spesifik (menggunakan operator site:)."""
    if not serper_key:
        raise ValueError("SERPER_API_KEY belum dipasang di menu Secrets Streamlit Cloud!")
        
    url_search = "https://" + "google." + "serper.dev/search"
    
    # Buat query spesifik menargetkan TikTok, Instagram, LinkedIn, X, & Facebook
    target = f'"{nama_lengkap}"' if nama_lengkap else f'"{username}"'
    if nama_lengkap and username:
        target = f'("{nama_lengkap}" OR "{username}")'
        
    query_spesifik = f'{target} (site:tiktok.com OR site:instagram.com OR site:linkedin.com OR site:facebook.com OR site:x.com)'
    
    res = requests.post(
        url_search,
        headers={
            "X-API-KEY": serper_key,
            "Content-Type": "application/json"
        },
        json={"q": query_spesifik, "gl": "id", "hl": "id"},
        timeout=15
    )
    if res.status_code != 200:
        return []
    
    data = res.json()
    hasil_web = []
    for item in data.get("organic", [])[:10]:
        hasil_web.append({
            "judul": item.get("title", ""),
            "link": item.get("link", ""),
            "cuplikan": item.get("snippet", "")
        })
    return hasil_web

def rangkum_profil_publik(nama, daftar_web, daftar_sosmed, daftar_foto, groq_key):
    """Merangkum semua temuan publik (web, sosmed, dan hasil lens) menjadi laporan profil rapi."""
    if not groq_key:
        return "GROQ_API_KEY belum dipasang di menu Secrets."
    if not daftar_web and not daftar_sosmed and not daftar_foto:
        return "Tidak ditemukan cukup informasi publik untuk dirangkum."

    client = Groq(api_key=groq_key, timeout=15.0)
    teks_data = f"Target Pencarian: {nama or 'Pencarian Berdasarkan Foto'}\n\n"
    
    if daftar_sosmed:
        teks_data += "Akun Sosmed Ditemukan:\n"
        for s in daftar_sosmed:
            teks_data += f"- {s['platform']}: {s['url']}\n"
    
    if daftar_foto:
        teks_data += "\nKecocokan Foto di Web (Google Lens):\n"
        for f in daftar_foto:
            teks_data += f"- {f['judul']} ({f['sumber']}): {f['link']}\n"

    if daftar_web:
        teks_data += "\nHasil Pencarian Web Publik:\n"
        for w in daftar_web:
            teks_data += f"- {w['judul']} ({w['link']}): {w['cuplikan']}\n"

    prompt = f"""
    Susun ringkasan jejak digital publik berdasarkan data hasil pencarian terbuka berikut dalam Bahasa Indonesia.
    Jangan mengarang fakta di luar data yang diberikan. Buat singkat, objektif, dan terstruktur dengan poin-poin:
    - **Ringkasan Temuan Utama:**
    - **Jejak Media Sosial & Platform:**
    - **Kemunculan Foto / Referensi Web:**

    Data:
    {teks_data[:12000]}
    """
    chat = client.chat.completions.create(
        messages=[{"role": "user", "content": prompt}],
        model="openai/gpt-oss-120b",
    )
    pilihan = next(iter(chat.choices))
    return pilihan.message.content

def cari_gambar_profil(nama_atau_username, serper_key):
    """Mencari foto profil publik yang terindeks berdasarkan nama atau username."""
    url_images = "https://" + "google." + "serper.dev/images"
    res = requests.post(
        url_images,
        headers={
            "X-API-KEY": serper_key,
            "Content-Type": "application/json"
        },
        json={"q": f'"{nama_atau_username}" (tiktok OR instagram OR linkedin)', "gl": "id"},
        timeout=15
    )
    if res.status_code != 200:
        return []
    
    data = res.json()
    gambar_ditemukan = []
    for item in data.get("images", [])[:6]:
        gambar_ditemukan.append({
            "judul": item.get("title", ""),
            "link_halaman": item.get("link", ""),
            "url_gambar": item.get("imageUrl", "")
        })
    return gambar_ditemukan

