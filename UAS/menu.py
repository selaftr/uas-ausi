from pathlib import Path

import streamlit as st

st.set_page_config(page_title="UAS Kelompok", page_icon="📚", layout="wide")


def beranda():
    st.title("📚 UAS Kelompok - Audit Sistem Informasi")
    st.write("Pilih program anggota pada menu di sebelah kiri.")


halaman = [st.Page(beranda, title="Beranda", icon="🏠", default=True)]

# Tambahkan anggota di sini: (nama folder, nama di menu)
ANGGOTA = [
    ("sela", "Sela Ayu Fitrotul Setyani"),
    ("iim", "Iim"),
]

for folder, nama in ANGGOTA:
    file = Path(__file__).parent / "anggota" / folder / "app.py"
    halaman.append(st.Page(file, title=nama, url_path=folder))

st.navigation(halaman).run()
