import os
import streamlit as st
from cek_sosmed import lacak_username
from mesin_serper import (
    upload_gambar_sementara,
    cari_foto_serper,
    jalankan_google_dorking,
    rangkum_profil_publik
)

st.set_page_config(page_title="OSINT Footprint Pro", page_icon="🕵️", layout="wide")

SERPER_KEY = os.environ.get("SERPER_API_KEY", "").strip()
GROQ_KEY = os.environ.get("GROQ_API_KEY", "").strip()

st.markdown("""
<style>
.stApp { background: radial-gradient(circle at top, #1c1900 0%, #09090b 55%, #030304 100%); color: #f4f4f5; }
section[data-testid="stSidebar"] { background: #0c0c0f; border-right: 1px solid rgba(255, 214, 0, 0.25); }
.stButton > button[kind="primary"] {
    background: #FFD600; color: #000000; font-weight: 800; border: none; border-radius: 999px;
    box-shadow: 0 0 20px rgba(255, 214, 0, 0.45);
}
.stButton > button[kind="primary"]:hover { background: #FFE838; box-shadow: 0 0 30px rgba(255, 214, 0, 0.8); }
.hero-osint { font-size: 2.6rem; font-weight: 900; color: #FFD600; text-shadow: 0 0 25px rgba(255, 214, 0, 0.45); margin-bottom: 0; }
</style>
""", unsafe_allow_html=True)

st.markdown("<div class='hero-osint'>🕵️ OSINT Digital Footprint Pro</div>", unsafe_allow_html=True)
st.caption("Pemindaian terpadu 25+ platform media sosial, Google Dorking otomatis, Reverse Image Search, dan analisis profil publik.")

with st.sidebar:
    st.markdown("<h3 style='color:#FFD600;'>🎯 Parameter Target</h3>", unsafe_allow_html=True)
    nama_input = st.text_input("Nama Lengkap:", placeholder="Contoh: Budi Santoso")
    username_input = st.text_input("Username (tanpa @):", placeholder="Contoh: budisantoso")
    foto_upload = st.file_uploader("Upload Foto Publik:", type=["jpg", "jpeg", "png"])
    st.divider()
    tombol_cari = st.button("⚡ Mulai Pemindaian Total", type="primary", use_container_width=True)
    st.info("⚖️ **Etika Penggunaan:** Gunakan hanya untuk audit jejak digital pribadi atau riset informasi publik yang sah.")

if tombol_cari:
    if not foto_upload and not nama_input.strip() and not username_input.strip():
        st.warning("⚠️ Isi minimal satu parameter target di panel kiri!")
        st.stop()

    sosmed_langsung = []
    dork_sosmed = []
    web_umum = []
    galeri_gambar = []
    hasil_lens = []

    if username_input.strip():
        with st.spinner(f"🔍 Memindai username '{username_input}' di 24 platform..."):
            sosmed_langsung = lacak_username(username_input.strip())

    if nama_input.strip() or username_input.strip():
        with st.spinner("🌐 Menjalankan Google Dorking (Sosmed, Web, & Galeri Foto)..."):
            try:
                dork_sosmed, web_umum, galeri_gambar = jalankan_google_dorking(
                    nama_input.strip(), username_input.strip(), SERPER_KEY
                )
            except Exception as e:
                st.error(f"Error Dorking: {e}")

    if foto_upload:
        with st.spinner("📸 Memindai foto di Google Lens..."):
            try:
                url_foto = upload_gambar_sementara(foto_upload.getvalue(), foto_upload.name)
                hasil_lens = cari_foto_serper(url_foto, SERPER_KEY)
            except Exception as e:
                st.error(f"Error Pemindaian Foto: {e}")

    # Kartu Metrik Ringkas
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Akun Username Cocok", f"{len(sosmed_langsung)} Platform")
    m2.metric("Profil Terindeks Google", f"{len(dork_sosmed)} Link")
    m3.metric("Jejak Web & Berita", f"{len(web_umum)} Artikel")
    m4.metric("Kecocokan Foto (Lens)", f"{len(hasil_lens)} Sumber")

    st.divider()

    # Tab Hasil Terstruktur
    tab1, tab2, tab3, tab4 = st.tabs([
        "📋 Laporan Analisis",
        "📱 Akun Media Sosial",
        "🖼️ Galeri & Reverse Image",
        "🌐 Jejak Web & Berita"
    ])

    with tab1:
        with st.container(border=True):
            with st.spinner("Menyusun laporan profil publik..."):
                laporan_ai = rangkum_profil_publik(
                    nama_input or username_input or "Target Foto",
                    sosmed_langsung, dork_sosmed, web_umum, hasil_lens, GROQ_KEY
                )
            st.markdown(laporan_ai)
            st.download_button("📥 Download Laporan OSINT (.md)", data=laporan_ai, file_name="laporan_osint.md", mime="text/markdown")

    with tab2:
        st.subheader("1. Pengecekan Username Langsung (24 Platform)")
        if sosmed_langsung:
            for s in sosmed_langsung:
                st.markdown(f"✅ **{s['platform']}** — [{s['url']}]({s['url']})")
        else:
            st.info("Tidak ditemukan akun langsung atau username belum diisi.")

        st.subheader("2. Profil Media Sosial Terindeks di Google (Dorking)")
        if dork_sosmed:
            for d in dork_sosmed:
                st.markdown(f"🔗 **[{d['judul']}]({d['link']})**\n> {d['cuplikan']}")
        else:
            st.info("Tidak ditemukan hasil dorking media sosial.")

    with tab3:
        if foto_upload:
            st.image(foto_upload, caption="Foto Target", width=200)
            st.subheader("Hasil Reverse Image Search (Google Lens)")
            if hasil_lens:
                for f in hasil_lens:
                    st.markdown(f"- **{f['judul']}** ({f['sumber']}) — [Buka Sumber]({f['link']})")
            else:
                st.warning("Tidak ada kecocokan foto identik di web terbuka.")

        if galeri_gambar:
            st.subheader("Galeri Foto Terindeks Terkait Nama/Username")
            cols_img = st.columns(3)
            for idx, g in enumerate(galeri_gambar):
                with cols_img[idx % 3]:
                    if g["img"]:
                        st.image(g["img"], caption=g["judul"][:40], use_container_width=True)
                        st.markdown(f"[Buka Halaman]({g['link']})")

    with tab4:
        if web_umum:
            for w in web_umum:
                st.markdown(f"📰 **[{w['judul']}]({w['link']})**\n> {w['cuplikan']}")
        else:
            st.info("Tidak ditemukan referensi web atau berita umum.")
