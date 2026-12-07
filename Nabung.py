import streamlit as st

st.set_page_config(page_title="Nabungin", page_icon="🐷", layout="centered")

st.markdown("""
<style>
.stApp { background: #072866; color: #ffffff; }
.stApp p, .stApp span, .stApp label { color: #ffffff !important; }
.stApp input { color: #111827 !important; background: #ffffff !important; }
</style>
""", unsafe_allow_html=True)

if "masuk" not in st.session_state:
    st.session_state.masuk = False

if not st.session_state.masuk:
    st.title("🐷 Nabungin")
    st.write("Selamat datang! Masukkan namamu untuk mulai.")
    nama = st.text_input("Nama kamu", placeholder="contoh: Raisa")
    if st.button("Masuk", type="primary"):
        if nama.strip():
            st.session_state.nama = nama.strip()
            st.session_state.masuk = True
            st.rerun()
        else:
            st.warning("Isi nama dulu ya.")
else:
    st.title(f"Halo, {st.session_state.get('nama', 'Teman')}!")
    st.write("Halaman tabungan berhasil tampil.")
    if st.button("Kembali ke Opening"):
        st.session_state.masuk = False
        st.rerun()