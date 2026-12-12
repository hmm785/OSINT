import requests
from concurrent.futures import ThreadPoolExecutor

PLATFORM_SOSMED = {
    "Instagram": "https://instagram.com{}/",
    "TikTok": "https://tiktok.com@{}",
    "Threads": "https://threads.net@{}",
    "X (Twitter)": "https://x.com{}",
    "YouTube": "https://youtube.com@{}",
    "GitHub": "https://github.com{}",
    "Telegram": "https://t.me{}",
    "LinkedIn": "https://linkedin.com{}/",
    "Pinterest": "https://pinterest.com{}/",
    "Reddit": "https://reddit.com{}/",
    "Medium": "https://medium.com@{}",
    "Linktree": "https://linktr.ee{}",
    "Behance": "https://behance.net{}",
    "Dribbble": "https://dribbble.com{}",
    "SoundCloud": "https://soundcloud.com{}",
    "Spotify": "https://spotify.com{}",
    "Twitch": "https://twitch.tv{}",
    "Steam": "https://steamcommunity.com{}",
    "Wattpad": "https://wattpad.com{}",
    "DeviantArt": "https://deviantart.com{}",
    "About.me": "https://about.me{}",
    "GitLab": "https://gitlab.com{}",
    "Vimeo": "https://vimeo.com{}",
    "Flickr": "https://flickr.com{}/",
}

def cek_satu_platform(nama_platform, url_template, username):
    url = url_template.format(username)
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    }
    try:
        res = requests.get(url, headers=headers, timeout=6, allow_redirects=True)
        teks_rendah = res.text.lower()
        indikator_kosong = [
            "page not found", "isn't available", "user not found",
            "sorry, this page", "couldn't find this account", "404 not found"
        ]
        if res.status_code == 200 and not any(kata in teks_rendah for kata in indikator_kosong):
            return (nama_platform, url, True)
    except Exception:
        pass
    return (nama_platform, url, False)

def lacak_username(username):
    hasil_ditemukan = []
    with ThreadPoolExecutor(max_workers=12) as executor:
        futures = [
            executor.submit(cek_satu_platform, nama, link, username)
            for nama, link in PLATFORM_SOSMED.items()
        ]
        for f in futures:
            platform, url, ada = f.result()
            if ada:
                hasil_ditemukan.append({"platform": platform, "url": url})
    return hasil_ditemukan
