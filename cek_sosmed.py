import requests
from concurrent.futures import ThreadPoolExecutor

PLATFORM_SOSMED = {
    "Instagram": "https://instagram.com{}/",
    "TikTok": "https://tiktok.com@{}",
    "X (Twitter)": "https://x.com{}",
    "GitHub": "https://github.com{}",
    "YouTube": "https://youtube.com@{}",
    "Pinterest": "https://pinterest.com{}/",
    "Reddit": "https://reddit.com{}/",
    "Medium": "https://medium.com@{}",
}

def cek_satu_platform(nama_platform, url_template, username):
    url = url_template.format(username)
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    }
    try:
        res = requests.get(url, headers=headers, timeout=6, allow_redirects=True)
        # Cek apakah halaman profil publik ditemukan
        if res.status_code == 200 and "Page Not Found" not in res.text and "Isn't Available" not in res.text:
            return (nama_platform, url, True)
    except Exception:
        pass
    return (nama_platform, url, False)

def lacak_username(username):
    hasil_ditemukan = []
    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = [
            executor.submit(cek_satu_platform, nama, link, username)
            for nama, link in PLATFORM_SOSMED.items()
        ]
        for f in futures:
            platform, url, ada = f.result()
            if ada:
                hasil_ditemukan.append({"platform": platform, "url": url})
    return hasil_ditemukan

# --- TES CEPAT ---
if __name__ == "__main__":
    user = input("Masukkan username yang mau dicek (tanpa @): ").strip()
    print(f"\n⏳ Memindai jejak publik '{user}' di berbagai platform...")
    akun = lacak_username(user)
    if akun:
        for item in akun:
            print(f"✅ Ditemukan di {item['platform']}: {item['url']}")
    else:
        print("❌ Tidak ditemukan akun publik dengan username tersebut.")
