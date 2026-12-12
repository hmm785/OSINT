import requests
from concurrent.futures import ThreadPoolExecutor

PLATFORM_UTAMA = {
    "Instagram": "".join(["https://", "https://instagram.com", "/{}/"]),
    "TikTok": "".join(["https://", "https://tiktok.com", "/@{}"]),
    "Threads": "".join(["https://", "www.threads.net", "/@{}"]),
    "X (Twitter)": "".join(["https://", "x.com", "/{}"]),
    "YouTube": "".join(["https://", "https://youtube.com", "/@{}"]),
    "GitHub": "".join(["https://", "github.com", "/{}"]),
    "Telegram": "".join(["https://", "t.me", "/{}"]),
    "LinkedIn": "".join(["https://", "https://linkedin.com", "/in/{}/"]),
    "Pinterest": "".join(["https://", "https://pinterest.com", "/{}/"]),
    "Reddit": "".join(["https://", "https://reddit.com", "/user/{}/"]),
    "Medium": "".join(["https://", "medium.com", "/@{}"]),
    "Linktree": "".join(["https://", "linktr.ee", "/{}"]),
    "Behance": "".join(["https://", "www.behance.net", "/{}"]),
    "Spotify": "".join(["https://", "https://spotify.com", "/user/{}"]),
    "Twitch": "".join(["https://", "www.twitch.tv", "/{}"]),
    "Steam": "".join(["https://", "steamcommunity.com", "/id/{}"]),
    "Wattpad": "".join(["https://", "https://wattpad.com", "/user/{}"]),
}

def buat_variasi_username(username_dasar):
    u = username_dasar.replace("@", "").strip().lower()
    if not u:
        return []
    kandidat = [
        u,
        f"{u}_",
        f"_{u}",
        f"{u}.id",
        f"{u}01",
        f"its{u}",
        f"{u}official"
    ]
    return list(dict.fromkeys(kandidat))

def cek_satu_url(nama_platform, username_varian, url):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    }
    try:
        res = requests.get(url, headers=headers, timeout=5, allow_redirects=True)
        teks = res.text.lower()
        indikator_kosong = [
            "page not found", "isn't available", "user not found",
            "sorry, this page", "couldn't find this account", "404 not found"
        ]
        if res.status_code == 200 and not any(k in teks for k in indikator_kosong):
            return {"platform": nama_platform, "username": username_varian, "url": url}
    except Exception:
        pass
    return None

def lacak_username(username_dasar, pakai_variasi=True):
    daftar_varian = buat_variasi_username(username_dasar) if pakai_variasi else [username_dasar.replace("@", "").strip()]
    if not daftar_varian or not daftar_varian[0]:
        return []

    tugas = []
    for varian in daftar_varian:
        for nama, template in PLATFORM_UTAMA.items():
            if varian != daftar_varian[0] and nama not in ("Instagram", "TikTok", "Threads", "X (Twitter)", "YouTube", "Telegram"):
                continue
            tugas.append((nama, varian, template.format(varian)))

    hasil_ditemukan = []
    with ThreadPoolExecutor(max_workers=15) as executor:
        futures = [executor.submit(cek_satu_url, n, v, u) for n, v, u in tugas]
        for f in futures:
            res = f.result()
            if res:
                hasil_ditemukan.append(res)
    return hasil_ditemukan
