import os
import streamlit as st
from cek_sosmed import lacak_username
from mesin_serper import (
    upload_gambar_sementara,
    cari_foto_serper,
    cari_info_nama_serper,
    rangkum_profil_publik
)

# Masukkan API Key di sini jika dijalankan di laptop lokal (kosongkan jika pakai Secrets Streamlit Cloud)
SERPER_KEY = os.environ.get("SERPER_API_KEY", "TEMPEL_SERPER_API_KEY_DI_SINI")
GROQ_KEY = os.environ.get("GROQ_API_KEY", "TEMPEL_GROQ_API_KEY_DI_SINI")

st.set_page_config(page_title="OSINT & Footprint Finder", page_icon="🔍", layout="wide")

st.title("🔍 Digital Footprint & OSINT Finder")
st.caption("Gabungan Reverse Image Search (Google Lens), Pelacak Username Sosmed, dan Ringkasan Jejak Publik.")

with st.sidebar:
    st.header("📝 Input Pencarian")
    foto_upload = st.file_uploader("1. Upload Foto (Opsional)", type=["jpg", "jpeg", "png"])
    nama_input = st.text_input("2. Nama Lengkap (Opsional)", placeholder="Contoh: Budi Santoso")
    username_input = st.text_input("3. Username Sosmed (Opsional)", placeholder="Contoh: budisantoso (tanpa @)")
    
    st.divider()
    tombol_cari = st.button("🚀 Pindai Jejak Publik", type="primary", use_container_width=True)
    st.warning("⚠️ Gunakan hanya untuk mengecek jejak digital pribadi atau riset publik yang sah.")

if tombol_cari:
    if not foto_upload and not nama_input.strip() and not username_input.strip():
        st.warning("Isi minimal satu input di panel kiri (Foto, Nama, atau Username)!")
    else:
        col1, col2 = st.columns([1, 1.3], gap="large")
        hasil_sosmed = []
        hasil_web = []
        hasil_foto = []

        with col1:
            if foto_upload:
                st.subheader("🖼️ Foto yang Dipindai")
                st.image(foto_upload, width=280)
                with st.spinner("Mengunggah & memindai kecocokan foto di Google Lens..."):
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
                    hasil_web = cari_info_nama_serper(nama_input.strip(), SERPER_KEY)

        with col2:
            # 1. Ringkasan Profil (jika ada nama atau sosmed)
            if nama_input.strip() or hasil_sosmed:
                st.subheader("📋 Ringkasan Jejak Publik")
                with st.container(border=True):
                    with st.spinner("Menyusun laporan profil..."):
                        ringkasan = rangkum_profil_publik(
                            nama_input or username_input, hasil_web, hasil_sosmed, GROQ_KEY
                        )
                    st.markdown(ringkasan)

            # 2. Hasil Akun Media Sosial
            if hasil_sosmed:
                st.subheader(f"🌐 Akun Media Sosial Ditemukan ({len(hasil_sosmed)})")
                for s in hasil_sosmed:
                    st.markdown(f"- **{s['platform']}**: [{s['url']}]({s['url']})")

            # 3. Hasil Kecocokan Foto (Google Lens)
            if foto_upload:
                st.subheader(f"📸 Kecocokan Foto di Internet ({len(hasil_foto)})")
                if hasil_foto:
                    for f in hasil_foto:
                        st.markdown(f"- **{f['judul']}** ({f['sumber']}) — [Buka Link]({f['link']})")
                else:
                    st.info("Tidak ditemukan foto identik di halaman web publik.")

            # 4. Hasil Web Umum
            if hasil_web:
                st.subheader("📰 Referensi Web & Berita")
                for w in hasil_web:
                    st.markdown(f"- **[{w['judul']}]({w['link']})**: {w['cuplikan']}")
