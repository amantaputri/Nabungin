import html
import json
import uuid
from pathlib import Path

import streamlit as st

st.set_page_config(
    page_title="Nabungin - Tabungan Digital Mahasiswa",
    page_icon="🐷",
    layout="centered",
)

DATA_FILE = Path("nabungin_data.json")
UPLOAD_DIR = Path("nabungin_uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_FILE_TYPES = ["pdf", "png", "jpg", "jpeg", "webp", "txt", "csv", "xlsx"]
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}

BULAN = [
    "Tanpa tenggat", "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
]
TAHUN = list(range(2026, 2037))
IKON = ["🎯", "✈️", "💻", "📱", "🎓", "🏠", "🚗", "🎮", "📚", "👟"]

# ---------- Tampilan (Mobile-First & Kontras Aman) ----------
st.markdown("""
<style>
:root {
    --bg-top: #0b3d91;
    --bg-mid: #06255f;
    --bg-bot: #041a45;
    --text-main: #f8fafc;
    --text-muted: #cbd5e1;
    --ink-dark: #0f172a;
    --ink-muted: #64748b;
    --card-bg: rgba(255, 255, 255, 0.08);
    --card-border: rgba(255, 255, 255, 0.28);
    --accent: #e11d48;
    --accent-hover: #be123c;
}

.stApp {
    background: linear-gradient(160deg, var(--bg-top) 0%, var(--bg-mid) 55%, var(--bg-bot) 100%);
    color: var(--text-main);
    min-height: 100vh;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 520px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

/* Teks umum di latar gelap */
.stApp p, .stApp span, .stApp label, .stApp li,
.stApp h1, .stApp h2, .stApp h3,
[data-testid="stWidgetLabel"] p,
[data-testid="stCaptionContainer"] p,
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li {
    color: var(--text-main);
}

/* Input teks & textarea: latar terang, teks & placeholder gelap jelas */
.stApp input, .stApp textarea {
    color: var(--ink-dark) !important;
    background-color: #f8fafc !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 12px !important;
    font-size: 16px !important;
}

.stApp input::placeholder, .stApp textarea::placeholder {
    color: var(--ink-muted) !important;
    opacity: 1 !important;
}

/* File uploader */
[data-testid="stFileUploader"] section {
    background-color: #f8fafc !important;
    border: 1.5px dashed #64748b !important;
    border-radius: 14px !important;
    padding: 14px !important;
}

[data-testid="stFileUploader"] section span,
[data-testid="stFileUploader"] section small,
[data-testid="stFileUploader"] section div {
    color: var(--ink-dark) !important;
}

[data-testid="stFileUploader"] button {
    background-color: #e2e8f0 !important;
    color: var(--ink-dark) !important;
    border: 1px solid #94a3b8 !important;
    border-radius: 10px !important;
}

[data-testid="stFileUploader"] [data-testid="stFileUploaderFileName"],
[data-testid="stFileUploader"] [data-testid="stFileUploaderFile"] span,
[data-testid="stFileUploader"] [data-testid="stFileUploaderFile"] small {
    color: #ffffff !important;
}

/* Selectbox & menu dropdown */
[data-baseweb="select"] > div {
    background-color: #f8fafc !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 12px !important;
    min-height: 44px;
}

[data-baseweb="select"] span,
[data-baseweb="select"] div,
[data-baseweb="select"] svg {
    color: var(--ink-dark) !important;
    fill: var(--ink-dark) !important;
}

[data-baseweb="popover"],
[data-baseweb="popover"] ul,
[data-baseweb="popover"] li,
[role="listbox"],
[role="option"] {
    background-color: #ffffff !important;
    color: var(--ink-dark) !important;
}

[role="option"]:hover,
[role="option"][aria-selected="true"] {
    background-color: #dbeafe !important;
    color: #0f172a !important;
}

/* Tombol */
[data-testid="stBaseButton-primary"] {
    background: var(--accent) !important;
    border: none !important;
    border-radius: 12px !important;
    min-height: 44px;
    font-weight: 600 !important;
}

[data-testid="stBaseButton-primary"]:hover {
    background: var(--accent-hover) !important;
}

[data-testid="stBaseButton-primary"] p,
[data-testid="stBaseButton-primary"] span {
    color: #ffffff !important;
}

[data-testid="stBaseButton-secondary"] {
    background: #f8fafc !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 12px !important;
    min-height: 44px;
    font-weight: 600 !important;
}

[data-testid="stBaseButton-secondary"]:hover {
    background: #e2e8f0 !important;
}

[data-testid="stBaseButton-secondary"] p,
[data-testid="stBaseButton-secondary"] span {
    color: var(--ink-dark) !important;
}

/* Download button */
[data-testid="stDownloadButton"] button {
    background: #f8fafc !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 12px !important;
    min-height: 40px;
}

[data-testid="stDownloadButton"] button p,
[data-testid="stDownloadButton"] button span {
    color: var(--ink-dark) !important;
    font-weight: 600 !important;
}

/* Progress bar */
[data-testid="stProgress"] > div > div {
    background-color: rgba(255, 255, 255, 0.22) !important;
    border-radius: 999px !important;
    height: 10px !important;
}

[data-testid="stProgress"] > div > div > div {
    background: linear-gradient(90deg, #38bdf8, #4ade80) !important;
    border-radius: 999px !important;
}

/* Kartu goals & item file */
[class*="st-key-goal_"] {
    background: var(--card-bg);
    border: 1px solid var(--card-border);
    border-radius: 18px;
    padding: 16px;
    margin-bottom: 12px;
    backdrop-filter: blur(8px);
}

.file-row {
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.22);
    border-radius: 14px;
    padding: 10px 12px;
    margin-bottom: 8px;
}

.file-name {
    font-size: 0.92rem;
    font-weight: 700;
    color: #ffffff !important;
    margin: 0 0 2px 0;
    word-break: break-word;
}

.file-meta {
    font-size: 0.78rem;
    color: #cbd5e1 !important;
    margin: 0;
}

.gtitle {
    font-size: 1.35rem;
    font-weight: 700;
    color: #ffffff !important;
    margin: 0 0 4px 0;
    line-height: 1.3;
    word-break: break-word;
}

.gsub {
    font-size: 0.88rem;
    color: #dbeafe !important;
    margin: 0 0 10px 0;
}

.gprog {
    font-size: 1rem;
    font-weight: 700;
    color: #ffffff !important;
    margin: 8px 0 2px 0;
}

.ghint {
    font-size: 0.88rem;
    color: #e2e8f0 !important;
    margin: 0 0 10px 0;
}

/* Expander */
[data-testid="stExpander"] {
    background: var(--card-bg);
    border: 1px solid var(--card-border);
    border-radius: 16px;
    margin-top: 8px;
}

[data-testid="stExpander"] summary {
    padding: 6px 4px;
}

[data-testid="stExpander"] summary p,
[data-testid="stExpander"] summary span,
[data-testid="stExpander"] summary svg {
    color: #ffffff !important;
    fill: #ffffff !important;
    font-weight: 600;
}

/* Kotak info */
[data-testid="stAlert"] {
    background-color: #eff6ff !important;
    border: 1px solid #93c5fd !important;
    border-radius: 14px !important;
}

[data-testid="stAlert"] p,
[data-testid="stAlert"] span,
[data-testid="stAlert"] svg {
    color: #1e3a8a !important;
    fill: #1e3a8a !important;
}

/* Layar depan (Welcome / Opening) */
.hero-card {
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.25);
    border-radius: 24px;
    padding: 24px 20px;
    margin-bottom: 18px;
    box-shadow: 0 16px 36px rgba(2, 12, 36, 0.45);
}

.pill-badge {
    display: inline-block;
    background: rgba(56, 189, 248, 0.2);
    border: 1px solid rgba(125, 211, 252, 0.45);
    color: #e0f2fe !important;
    font-size: 0.78rem;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 999px;
    margin-bottom: 12px;
}

.welcome {
    font-size: 2rem;
    font-weight: 800;
    color: #ffffff !important;
    margin: 0 0 8px 0;
    line-height: 1.15;
}

.welcome-sub {
    font-size: 0.98rem;
    color: #dbeafe !important;
    margin: 0 0 16px 0;
    line-height: 1.5;
}

.feature-list {
    margin: 0;
    padding-left: 18px;
    color: #e2e8f0 !important;
    font-size: 0.9rem;
    line-height: 1.6;
}

/* Header & ringkasan saldo */
.hrow {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 10px;
}

.avatar {
    width: 56px;
    height: 56px;
    border-radius: 50%;
    font-size: 1.65rem;
    background: linear-gradient(135deg, #2563eb, #38bdf8);
    border: 2px solid rgba(255, 255, 255, 0.65);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    overflow: hidden;
}

.avatar-img-wrap [data-testid="stImage"] {
    width: 58px;
    height: 58px;
    flex-shrink: 0;
}

.avatar-img-wrap [data-testid="stImage"] img {
    width: 58px !important;
    height: 58px !important;
    object-fit: cover !important;
    border-radius: 50% !important;
    border: 2px solid rgba(255, 255, 255, 0.75) !important;
}

.hello {
    font-size: 1.35rem;
    font-weight: 700;
    color: #ffffff !important;
    line-height: 1.25;
    word-break: break-word;
}

.sum {
    background: linear-gradient(135deg, #1d4ed8 0%, #0284c7 65%, #0ea5e9 100%);
    border: 1px solid rgba(255, 255, 255, 0.25);
    border-radius: 22px;
    padding: 20px;
    margin: 10px 0 16px 0;
    box-shadow: 0 14px 32px rgba(2, 132, 199, 0.35);
}

.sum .lbl {
    font-size: 0.82rem;
    color: #f0f9ff !important;
    opacity: 0.92;
    margin: 0 0 2px 0;
}

.sum .big {
    font-size: 1.85rem;
    font-weight: 800;
    color: #ffffff !important;
    margin: 0 0 12px 0;
    line-height: 1.2;
}

.sum .mid {
    font-size: 1.3rem;
    font-weight: 700;
    color: #ffffff !important;
    margin: 0;
    line-height: 1.25;
}

@media (max-width: 600px) {
    .block-container {
        padding-top: 1rem;
        padding-left: 1rem;
        padding-right: 1rem;
    }
    .hero-card {
        padding: 20px 16px;
        border-radius: 20px;
    }
    .welcome {
        font-size: 1.7rem;
    }
    .sum .big {
        font-size: 1.6rem;
    }
    .sum .mid {
        font-size: 1.15rem;
    }
    .gtitle {
        font-size: 1.2rem;
    }
}
</style>
""", unsafe_allow_html=True)


# ---------- Data & File ----------
def load() -> dict:
    if DATA_FILE.exists():
        try:
            data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
            data.setdefault("name", "")
            data.setdefault("wallet", 5_000_000)
            data.setdefault("goals", [])
            data.setdefault("next_id", 1)
            data.setdefault("avatar_file", "")
            data.setdefault("files", [])
            return data
        except (json.JSONDecodeError, OSError):
            pass
    return {
        "name": "",
        "wallet": 5_000_000,
        "goals": [],
        "next_id": 1,
        "avatar_file": "",
        "files": [],
    }


def save():
    try:
        DATA_FILE.write_text(json.dumps(S(), ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError:
        pass


def S() -> dict:
    return st.session_state.data


def rp(n: int) -> str:
    return "Rp " + f"{int(n):,}".replace(",", ".")


def angka(teks: str) -> int:
    d = "".join(ch for ch in str(teks) if ch.isdigit())
    return int(d) if d else 0


def format_ukuran(size_bytes: int) -> str:
    if size_bytes < 1024:
        return f"{size_bytes} B"
    if size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    return f"{size_bytes / (1024 * 1024):.1f} MB"


def find(gid: int):
    for g in S()["goals"]:
        if g["id"] == gid:
            return g
    return None


def safe_unlink(path: Path):
    try:
        if path.exists() and path.is_file():
            path.unlink()
    except OSError:
        pass


# ---------- Callback ----------
def cb_format(key: str):
    """Beri titik ribuan setelah pengguna selesai mengetik (Enter / pindah kolom)."""
    d = angka(st.session_state.get(key, ""))
    st.session_state[key] = f"{d:,}".replace(",", ".") if d else ""


def cb_enter():
    nama = st.session_state.get("name_in", "").strip()
    if not nama:
        st.toast("Isi namamu dulu ya.", icon="⚠️")
        return
    S()["name"] = nama
    save()
    st.session_state.entered = True


def cb_back_welcome():
    st.session_state.name_in = S().get("name", "")
    st.session_state.entered = False


def cb_topup():
    n = angka(st.session_state.get("inp_wallet", ""))
    if n <= 0:
        st.toast("Masukkan nominal yang valid.", icon="⚠️")
        return
    S()["wallet"] += n
    st.session_state.inp_wallet = ""
    save()
    st.toast(f"Top up {rp(n)} berhasil.", icon="✅")


def cb_tarik():
    n = angka(st.session_state.get("inp_wallet", ""))
    if n <= 0:
        st.toast("Masukkan nominal yang valid.", icon="⚠️")
    elif n > S()["wallet"]:
        st.toast("Saldo dompet tidak cukup.", icon="⚠️")
    else:
        S()["wallet"] -= n
        st.session_state.inp_wallet = ""
        save()
        st.toast(f"Tarik {rp(n)} berhasil.", icon="✅")


def cb_tarik_semua():
    if S()["wallet"] <= 0:
        st.toast("Saldo dompet sudah Rp 0.", icon="ℹ️")
        return
    S()["wallet"] = 0
    save()
    st.toast("Semua saldo dompet ditarik.", icon="✅")


def cb_isi(gid: int):
    key = f"inp_{gid}"
    n = angka(st.session_state.get(key, ""))
    g = find(gid)
    if not g or n <= 0:
        st.toast("Masukkan nominal yang valid.", icon="⚠️")
    elif n > S()["wallet"]:
        st.toast("Saldo dompet tidak cukup.", icon="⚠️")
    else:
        S()["wallet"] -= n
        g["saved"] += n
        st.session_state[key] = ""
        save()
        st.toast(f"Berhasil isi {rp(n)} ke {g['name']}.", icon="✅")


def cb_tarik_goal(gid: int):
    key = f"inp_{gid}"
    n = angka(st.session_state.get(key, ""))
    g = find(gid)
    if not g or n <= 0:
        st.toast("Masukkan nominal yang valid.", icon="⚠️")
    elif n > g["saved"]:
        st.toast("Tabungan di goals ini tidak cukup.", icon="⚠️")
    else:
        g["saved"] -= n
        S()["wallet"] += n
        st.session_state[key] = ""
        save()
        st.toast(f"Tarik {rp(n)} dari {g['name']} ke dompet.", icon="✅")


def cb_ask_delete(gid: int):
    st.session_state.confirm_del = gid


def cb_cancel_delete():
    st.session_state.confirm_del = None


def cb_delete(gid: int):
    g = find(gid)
    if g:
        S()["wallet"] += g["saved"]
        S()["goals"] = [x for x in S()["goals"] if x["id"] != gid]
    st.session_state.confirm_del = None
    save()
    st.toast("Goals dihapus, dana dikembalikan ke dompet.", icon="🗑️")


def cb_new_goal():
    nama = st.session_state.get("new_name", "").strip()
    target = angka(st.session_state.get("new_target", ""))
    if not nama or target <= 0:
        st.toast("Isi nama goals dan target dengan benar.", icon="⚠️")
        return
    gid = S().get("next_id", 1)
    S()["next_id"] = gid + 1
    S()["goals"].append({
        "id": gid,
        "name": nama,
        "target": target,
        "saved": 0,
        "bulan": st.session_state.get("new_bulan", BULAN[0]),
        "tahun": st.session_state.get("new_tahun", TAHUN[0]),
        "icon": st.session_state.get("new_icon", IKON[0]),
    })
    st.session_state.new_name = ""
    st.session_state.new_target = ""
    save()
    st.toast("Goals tersimpan.", icon="🎯")


def reset_avatar():
    old_name = S().get("avatar_file", "")
    if old_name:
        safe_unlink(UPLOAD_DIR / old_name)
    S()["avatar_file"] = ""
    st.session_state.avatar_version = st.session_state.get("avatar_version", 0) + 1
    save()
    st.toast("Foto profil dikembalikan ke emoji.", icon="🔄")


def hapus_file_lampiran(file_id: str):
    tersisa = []
    for item in S().get("files", []):
        if item.get("id") == file_id:
            safe_unlink(UPLOAD_DIR / item.get("stored_name", ""))
        else:
            tersisa.append(item)
    S()["files"] = tersisa
    save()
    st.toast("File dihapus.", icon="🗑️")


# ---------- Tampilan halaman ----------
def show_welcome():
    st.markdown("""
    <div class="hero-card">
        <div class="pill-badge">✨ Selamat Datang · Tabungan Mahasiswa</div>
        <p class="welcome">🐷 Nabungin</p>
        <p class="welcome-sub">Atur pos tabungan kuliah, laptop, atau liburan. Mulai dari nominal kecil dan pantau progresmu kapan saja.</p>
        <ul class="feature-list">
            <li>Pisahkan dana dompet dan target tabungan</li>
            <li>Pantau persentase dan sisa target secara langsung</li>
            <li>Ubah foto profil dan simpan file pendukung</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

    st.text_input("Siapa namamu?", placeholder="contoh: Raisa", key="name_in")
    st.button("Mulai Nabung →", type="primary", use_container_width=True, on_click=cb_enter)


def show_header(d: dict):
    avatar_filename = d.get("avatar_file", "")
    avatar_path = UPLOAD_DIR / avatar_filename if avatar_filename else None

    col_h, col_btn = st.columns([3, 1.15])
    with col_h:
        st.markdown('<div class="hrow">', unsafe_allow_html=True)
        if avatar_path and avatar_path.exists():
            st.markdown('<div class="avatar-img-wrap">', unsafe_allow_html=True)
            st.image(str(avatar_path), width=58)
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="avatar">🐷</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="hello">Halo, {html.escape(d["name"])}!</div></div>', unsafe_allow_html=True)

    with col_btn:
        st.button("Opening", key="btn_to_welcome", use_container_width=True, on_click=cb_back_welcome)


def show_profile_and_files(d: dict):
    with st.expander("🖼️ Ubah Foto Profil & 📂 File"):
        st.markdown("**Foto Profil**")
        av_ver = st.session_state.get("avatar_version", 0)
        uploaded_avatar = st.file_uploader(
            "Pilih foto profil",
            type=["png", "jpg", "jpeg", "webp"],
            key=f"up_avatar_{av_ver}",
            label_visibility="collapsed",
        )
        if uploaded_avatar is not None:
            ext = Path(uploaded_avatar.name).suffix.lower() or ".png"
            old_avatar = d.get("avatar_file", "")
            if old_avatar:
                safe_unlink(UPLOAD_DIR / old_avatar)
            new_avatar_name = f"avatar_{uuid.uuid4().hex[:10]}{ext}"
            (UPLOAD_DIR / new_avatar_name).write_bytes(uploaded_avatar.getvalue())