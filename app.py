import os
import streamlit as st
from cek_sosmed import lacak_username
from mesin_serper import (
    upload_gambar_sementara,
    cari_foto_serper,
    cari_info_nama_serper,
    rangkum_profil_publik
)

st.set_page_config(page_title="Footprint & OSINT Finder", page_icon="🔍", layout="wide")

SERPER_KEY = os.environ.get("SERPER_API_KEY", "").strip()
GROQ_KEY = os.environ.get("GROQ_API_KEY", "").strip()

st.markdown("""
<style>
.stApp { background-color: #09090b; color: #f4f4f5; }
.stButton > button[kind="primary"] {
    background: #FFD600; color: #000000; font-weight: 800; border: none; border-radius: 999px;
}
.stButton > button[kind="primary"]:hover {
    background: #FFE838; box-shadow: 0 0 20px rgba(255, 214, 0, 0.6);
}
</style>
""", unsafe_allow_html=True)

st.title("🔍 Digital Footprint & OSINT Finder")
st.caption("Gabungan Reverse Image Search (Google Lens), Pelacak Username Sosmed, dan Ringkasan Jejak Publik.")

with st.sidebar:
    st.header("📝 Input Pencarian")
    foto_upload = st.file_uploader("1. Upload Foto (Opsional)", type=["jpg", "jpeg", "png"])
    nama_input = st.text_input("2. Nama Lengkap (Opsional)", placeholder="Contoh: Budi Santoso")
    username_input = st.text_input("3. Username Sosmed (Opsional)", placeholder="Contoh: budisantoso (tanpa @)")
    st.divider()
    tombol_cari = st.button("🚀 Pindai Jejak Publik", type="primary", use_container_width=True)
    st.info("⚠️ Gunakan hanya untuk mengecek jejak digital pribadi atau riset informasi publik yang sah.")

if tombol_cari:
    if not foto_upload and not nama_input.strip() and not username_input.strip():
        st.warning("Isi minimal satu input di panel kiri (Foto, Nama, atau Username)!")
        st.stop()

    hasil_sosmed = []
    hasil_web = []
    hasil_foto = []

    if foto_upload:
        st.image(foto_upload, caption="Foto Target", width=220)
        with st.spinner("Mengunggah & memindai foto di Google Lens..."):
            try:
                url_foto = upload_gambar_sementara(foto_upload.getvalue(), foto_upload.name)
                hasil_foto = cari_foto_serper(url_foto, SERPER_KEY)
            except Exception as e:
                st.error(f"Gagal memindai foto: {e}")

    if username_input.strip():
        with st.spinner(f"Melacak username '{username_input}' di media sosial..."):
            hasil_sosmed = lacak_username(username_input.strip())

    if nama_input.strip():
        with st.spinner(f"Mencari informasi publik '{nama_input}'..."):
            try:
                hasil_web = cari_info_nama_serper(nama_input.strip(), SERPER_KEY)
            except Exception as e:
                st.error(f"Gagal mencari nama: {e}")

    st.divider()

    if nama_input.strip() or hasil_sosmed or hasil_foto:
        st.subheader("📋 Ringkasan Jejak Publik")
        with st.container(border=True):
            with st.spinner("Menyusun laporan profil..."):
                ringkasan = rangkum_profil_publik(
                    nama_input or username_input, hasil_web, hasil_sosmed, hasil_foto, GROQ_KEY
                )
            st.markdown(ringkasan)

    if hasil_sosmed:
        st.subheader(f"🌐 Akun Media Sosial Ditemukan ({len(hasil_sosmed)})")
        with st.container(border=True):
            for s in hasil_sosmed:
                st.markdown(f"- **{s['platform']}**: [{s['url']}]({s['url']})")

    if foto_upload:
        st.subheader(f"📸 Kecocokan Foto di Internet ({len(hasil_foto)})")
        with st.container(border=True):
            if hasil_foto:
                for f in hasil_foto:
                    st.markdown(f"- **{f['judul']}** ({f['sumber']}) — [Buka Link]({f['link']})")
            else:
                st.info("Tidak ditemukan foto identik di halaman web publik.")

    if hasil_web:
        st.subheader("📰 Referensi Web & Berita")
        with st.container(border=True):
            for w in hasil_web:
                st.markdown(f"- **[{w['judul']}]({w['link']})**: {w['cuplikan']}")
