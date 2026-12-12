import os
import base64
import requests
from groq import Groq

def upload_gambar_sementara(file_bytes, nama_file):
    """Mengunggah foto sementara ke ImgBB (aman untuk server cloud) dan otomatis hapus dalam 10 menit."""
    imgbb_key = os.environ.get("IMGBB_API_KEY", "").strip()
    if not imgbb_key:
        raise ValueError("IMGBB_API_KEY belum dipasang di menu Secrets Streamlit Cloud!")

    url_imgbb = "".join(["https://", "api.", "imgbb.", "com/1/upload"])
    gambar_base64 = base64.b64encode(file_bytes).decode("utf-8")

    res = requests.post(
        url_imgbb,
        data={
            "key": imgbb_key,
            "image": gambar_base64,
            "expiration": 600  # Foto otomatis terhapus dari server setelah 10 menit demi privasi
        },
        timeout=20
    )
    if res.status_code == 200:
        data = res.json()
        url_publik = data.get("data", {}).get("url")
        if url_publik:
            return url_publik

    raise ValueError(f"Gagal upload ke ImgBB (Kode {res.status_code}): {res.text[:150]}")

def cari_foto_serper(image_url, serper_key):
    if not serper_key:
        raise ValueError("SERPER_API_KEY belum dipasang di Secrets!")
    url_lens = "https://" + "google." + "serper.dev/lens"
    res = requests.post(url_lens, headers={"X-API-KEY": serper_key, "Content-Type": "application/json"}, json={"url": image_url}, timeout=15)
    if res.status_code != 200:
        return []
    return [
        {"judul": item.get("title", "Tanpa Judul"), "link": item.get("link", ""), "sumber": item.get("source", "")}
        for item in res.json().get("organic", [])[:10]
    ]

def jalankan_google_dorking(nama, username, serper_key):
    """Menjalankan 3 kategori Google Dorking sekaligus: Sosmed, Web Umum/Berita, dan Gambar Profil."""
    if not serper_key:
        raise ValueError("SERPER_API_KEY belum dipasang di Secrets!")

    url_search = "https://" + "google." + "serper.dev/search"
    url_images = "https://" + "google." + "serper.dev/images"
    headers = {"X-API-KEY": serper_key, "Content-Type": "application/json"}

    kata_kunci = f'"{nama}"' if nama else f'"{username}"'
    if nama and username:
        kata_kunci = f'("{nama}" OR "{username}")'

    # 1. Dork Khusus Media Sosial
    q_sosmed = f'{kata_kunci} (site:tiktok.com OR site:instagram.com OR site:linkedin.com OR site:facebook.com OR site:x.com OR site:youtube.com)'
    res_sosmed = requests.post(url_search, headers=headers, json={"q": q_sosmed, "gl": "id", "hl": "id"}, timeout=15)
    hasil_dork_sosmed = [
        {"judul": i.get("title", ""), "link": i.get("link", ""), "cuplikan": i.get("snippet", "")}
        for i in (res_sosmed.json().get("organic", [])[:10] if res_sosmed.status_code == 200 else [])
    ]

    # 2. Dork Berita, Portofolio & Dokumen Publik
    q_web = f'{kata_kunci} -site:tiktok.com -site:instagram.com'
    res_web = requests.post(url_search, headers=headers, json={"q": q_web, "gl": "id", "hl": "id"}, timeout=15)
    hasil_web = [
        {"judul": i.get("title", ""), "link": i.get("link", ""), "cuplikan": i.get("snippet", "")}
        for i in (res_web.json().get("organic", [])[:8] if res_web.status_code == 200 else [])
    ]

    # 3. Pencarian Galeri Foto Publik Terindeks
    res_img = requests.post(url_images, headers=headers, json={"q": f'{kata_kunci} profile OR tiktok OR instagram', "gl": "id"}, timeout=15)
    hasil_gambar = [
        {"judul": i.get("title", ""), "link": i.get("link", ""), "img": i.get("imageUrl", "")}
        for i in (res_img.json().get("images", [])[:6] if res_img.status_code == 200 else [])
    ]

    return hasil_dork_sosmed, hasil_web, hasil_gambar

def rangkum_profil_publik(target, sosmed_langsung, dork_sosmed, web_umum, hasil_lens, groq_key):
    if not groq_key:
        return "GROQ_API_KEY belum dipasang di Secrets."
    if not any([sosmed_langsung, dork_sosmed, web_umum, hasil_lens]):
        return "Tidak ditemukan cukup data publik untuk dianalisis."

    client = Groq(api_key=groq_key, timeout=15.0)
    laporan = f"Target Analisis: {target}\n\n"
    if sosmed_langsung:
        laporan += "Akun Username Ditemukan Langsung:\n" + "\n".join([f"- {s['platform']}: {s['url']}" for s in sosmed_langsung]) + "\n\n"
    if dork_sosmed:
        laporan += "Profil Sosmed Terindeks Google:\n" + "\n".join([f"- {d['judul']} ({d['link']}): {d['cuplikan']}" for d in dork_sosmed]) + "\n\n"
    if web_umum:
        laporan += "Jejak Web & Berita:\n" + "\n".join([f"- {w['judul']} ({w['link']}): {w['cuplikan']}" for w in web_umum]) + "\n\n"
    if hasil_lens:
        laporan += "Kecocokan Foto (Lens):\n" + "\n".join([f"- {f['judul']} ({f['sumber']}): {f['link']}" for f in hasil_lens])

    prompt = f"""
    Bertindaklah sebagai analis OSINT profesional. Susun laporan ringkasan jejak digital publik secara objektif dalam Bahasa Indonesia berdasarkan data berikut (jangan mengarang di luar data):
    - **🎯 Ringkasan Identitas Publik:**
    - **📱 Akun Media Sosial Terdeteksi:**
    - **🌐 Jejak Web, Berita & Portofolio:**
    - **📸 Analisis Kecocokan Visual:**

    Data Temuan:
    {laporan[:14000]}
    """
    chat = client.chat.completions.create(
        messages=[{"role": "user", "content": prompt}],
        model="openai/gpt-oss-120b",
    )
    pilihan = next(iter(chat.choices))
    return pilihan.message.content
