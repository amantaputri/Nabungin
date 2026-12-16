import html
import json
import uuid
from pathlib import Path

import streamlit as st

from ai_tabungan import tampilkan_ai
from datetime import date

st.set_page_config(
    page_title="Nabungin - Tabungan Digital Mahasiswa",
    page_icon="🐷",
    layout="centered",
)

DATA_FILE = Path("nabungin_data.json")
UPLOAD_DIR = Path("nabungin_uploads")
try:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
except OSError:
    pass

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

.stApp p, .stApp span, .stApp label, .stApp li,
.stApp h1, .stApp h2, .stApp h3,
[data-testid="stWidgetLabel"] p,
[data-testid="stCaptionContainer"] p,
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li {
    color: var(--text-main);
}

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

[data-testid="stProgress"] > div > div {
    background-color: rgba(255, 255, 255, 0.22) !important;
    border-radius: 999px !important;
    height: 10px !important;
}

[data-testid="stProgress"] > div > div > div {
    background: linear-gradient(90deg, #38bdf8, #4ade80) !important;
    border-radius: 999px !important;
}

[class*="st-key-goal_"] {
    background: var(--card-bg);
    border: 1px solid var(--card-border);
    border-radius: 18px;
    padding: 16px;
    margin-bottom: 12px;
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

/* Layar Opening / Welcome 1 Layar */
.hero-card {
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.25);
    border-radius: 24px;
    padding: 22px 18px;
    margin-bottom: 14px;
    box-shadow: 0 16px 36px rgba(2, 12, 36, 0.45);
}

.pill-badge {
    display: inline-block;
    background: rgba(56, 189, 248, 0.2);
    border: 1px solid rgba(125, 211, 252, 0.45);
    color: #e0f2fe !important;
    font-size: 0.76rem;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 999px;
    margin-bottom: 10px;
}

.welcome {
    font-size: 1.95rem;
    font-weight: 800;
    color: #ffffff !important;
    margin: 0 0 8px 0;
    line-height: 1.15;
}

.welcome-sub {
    font-size: 0.94rem;
    color: #dbeafe !important;
    margin: 0 0 14px 0;
    line-height: 1.5;
}

.steps-wrap {
    display: flex;
    flex-direction: column;
    gap: 10px;
}

.step-box {
    display: flex;
    align-items: flex-start;
    gap: 11px;
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-radius: 15px;
    padding: 10px 12px;
}

.step-num {
    width: 26px;
    height: 26px;
    border-radius: 999px;
    background: linear-gradient(135deg, #2563eb, #38bdf8);
    color: #ffffff !important;
    font-size: 0.78rem;
    font-weight: 800;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    margin-top: 1px;
}

.step-title {
    font-size: 0.9rem;
    font-weight: 700;
    color: #ffffff !important;
    margin: 0 0 2px 0;
    line-height: 1.25;
}

.step-desc {
    font-size: 0.82rem;
    color: #cbd5e1 !important;
    margin: 0;
    line-height: 1.38;
}

.gate-card {
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.25);
    border-radius: 22px;
    padding: 18px;
    margin-bottom: 12px;
}

.gate-title {
    font-size: 1.05rem;
    font-weight: 700;
    color: #ffffff !important;
    margin: 0 0 4px 0;
}

.gate-sub {
    font-size: 0.84rem;
    color: #cbd5e1 !important;
    margin: 0 0 12px 0;
    line-height: 1.4;
}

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
    .hero-card, .gate-card {
        padding: 18px 15px;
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
def default_data() -> dict:
    return {
        "name": "",
        "wallet": 0,
        "goals": [],
        "next_id": 1,
        "avatar_file": "",
        "files": [],
    }


def load() -> dict:
    base = default_data()
    if DATA_FILE.exists():
        try:
            data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                base["name"] = str(data.get("name", ""))
                raw_wallet = int(data.get("wallet", 0) or 0)
                goals = data.get("goals") if isinstance(data.get("goals"), list) else []
                files = data.get("files") if isinstance(data.get("files"), list) else []

                # Jika file lama masih memuat saldo bawaan awal 5.000.000 saat belum ada goals/file, set ke 0
                if raw_wallet == 5_000_000 and not goals and not files:
                    raw_wallet = 0

                base["wallet"] = max(0, raw_wallet)
                base["goals"] = goals
                base["next_id"] = int(data.get("next_id", 1) or 1)
                base["avatar_file"] = str(data.get("avatar_file", "") or "")
                base["files"] = files
                try:
                    DATA_FILE.write_text(
                        json.dumps(base, ensure_ascii=False, indent=2),
                        encoding="utf-8",
                    )
                except OSError:
                    pass
                return base
        except (json.JSONDecodeError, OSError, ValueError, TypeError):
            pass
    return base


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


def simpan_avatar_bytes(raw_bytes: bytes, original_name: str):
    ext = Path(original_name).suffix.lower() or ".png"
    old_avatar = S().get("avatar_file", "")
    if old_avatar:
        safe_unlink(UPLOAD_DIR / old_avatar)
    new_avatar_name = f"avatar_{uuid.uuid4().hex[:10]}{ext}"
    try:
        (UPLOAD_DIR / new_avatar_name).write_bytes(raw_bytes)
    except OSError:
        pass
    S()["avatar_file"] = new_avatar_name
    st.session_state.avatar_version = st.session_state.get("avatar_version", 0) + 1


# ---------- Callback ----------
def cb_format(key: str):
    d = angka(st.session_state.get(key, ""))
    st.session_state[key] = f"{d:,}".replace(",", ".") if d else ""


def cb_enter():
    nama = st.session_state.get("name_in", "").strip()
    if not nama:
        st.toast("Isi nama profilmu dulu sebelum buka tabungan goals.", icon="⚠️")
        return

    w_ver = st.session_state.get("welcome_avatar_version", 0)
    up_av = st.session_state.get(f"welcome_up_avatar_{w_ver}")
    if up_av is not None:
        simpan_avatar_bytes(up_av.getvalue(), up_av.name)
        st.session_state.welcome_avatar_version = w_ver + 1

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
        g.setdefault("riwayat", []).append({"tgl": date.today().isoformat(), "jumlah": n})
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
        g.setdefault("riwayat", []).append({"tgl": date.today().isoformat(), "jumlah": -n})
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
    d = S()
    avatar_filename = d.get("avatar_file", "")
    avatar_path = UPLOAD_DIR / avatar_filename if avatar_filename else None

    st.markdown("""
    <div class="hero-card">
        <div class="pill-badge">✨ Nabungin · Tabungan Digital Mahasiswa</div>
        <p class="welcome">🐷 Nabungin</p>
        <p class="welcome-sub">
            Biar uang jajan, honor freelance, atau sisa bulanan nggak habis tanpa jejak.
            Pisahkan saldo dompet dengan target goals kuliah, laptop, atau rencana liburanmu.
        </p>
        <div class="steps-wrap">
            <div class="step-box">
                <div class="step-num">01</div>
                <div>
                    <p class="step-title">Lengkapi Nama & Foto Profil</p>
                    <p class="step-desc">Isi nama panggilan dan pasang foto profil untuk membuka ruang tabunganmu.</p>
                </div>
            </div>
            <div class="step-box">
                <div class="step-num">02</div>
                <div>
                    <p class="step-title">Atur Saldo Dompet & Buat Goals</p>
                    <p class="step-desc">Top up saldo simulasi, lalu tentukan target nominal, ikon, dan tenggat goals.</p>
                </div>
            </div>
            <div class="step-box">
                <div class="step-num">03</div>
                <div>
                    <p class="step-title">Nabung Bertahap & Simpan File</p>
                    <p class="step-desc">Isi goals sedikit demi sedikit, pantau persentase, dan lampirkan file catatan.</p>
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="gate-card">
        <p class="gate-title">Langkah Terakhir Sebelum Masuk Goals</p>
        <p class="gate-sub">Isi nama profil terlebih dahulu agar akses ke halaman tabungan goals terbuka.</p>
    """, unsafe_allow_html=True)

    if avatar_path and avatar_path.exists():
        st.markdown('<div class="hrow"><div class="avatar-img-wrap">', unsafe_allow_html=True)
        st.image(str(avatar_path), width=56)
        st.markdown('</div><div><p class="step-title">Foto profil aktif</p><p class="step-desc">Bisa diganti di bawah atau di menu profil.</p></div></div>', unsafe_allow_html=True)

    st.text_input("Nama profil (wajib)", placeholder="contoh: Raisa", key="name_in")

    w_ver = st.session_state.get("welcome_avatar_version", 0)
    st.file_uploader(
        "Foto profil (opsional)",
        type=["png", "jpg", "jpeg", "webp"],
        key=f"welcome_up_avatar_{w_ver}",
    )

    st.markdown('</div>', unsafe_allow_html=True)

    st.button(
        "Simpan Profil & Buka Tabungan Goals →",
        type="primary",
        width="stretch",
        on_click=cb_enter,
    )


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
        st.button("Opening", key="btn_to_welcome", width="stretch", on_click=cb_back_welcome)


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
            simpan_avatar_bytes(uploaded_avatar.getvalue(), uploaded_avatar.name)
            save()
            st.toast("Foto profil diperbarui!", icon="🖼️")
            st.rerun()

        if d.get("avatar_file"):
            st.button(
                "Pakai emoji default",
                key="btn_reset_avatar",
                width="stretch",
                on_click=reset_avatar,
            )

        st.divider()
        st.markdown("**Tambah File (Bukti Top-up / Catatan / Dokumen)**")
        file_ver = st.session_state.get("file_version", 0)
        uploaded_files = st.file_uploader(
            "Unggah satu atau beberapa file",
            type=ALLOWED_FILE_TYPES,
            accept_multiple_files=True,
            key=f"up_files_{file_ver}",
            label_visibility="collapsed",
        )
        catatan = st.text_input(
            "Catatan file (opsional)",
            placeholder="contoh: Bukti transfer bulan Desember",
            key=f"file_note_{file_ver}",
        )
        if st.button("Simpan File", type="primary", width="stretch", key="btn_save_files"):
            if not uploaded_files:
                st.toast("Pilih file dulu sebelum menyimpan.", icon="⚠️")
            else:
                for uf in uploaded_files:
                    ext = Path(uf.name).suffix.lower()
                    stored_name = f"doc_{uuid.uuid4().hex[:10]}{ext}"
                    raw_bytes = uf.getvalue()
                    try:
                        (UPLOAD_DIR / stored_name).write_bytes(raw_bytes)
                    except OSError:
                        pass
                    d["files"].append({
                        "id": uuid.uuid4().hex[:8],
                        "original_name": uf.name,
                        "stored_name": stored_name,
                        "size": len(raw_bytes),
                        "note": catatan.strip(),
                    })
                st.session_state.file_version = file_ver + 1
                save()
                st.toast(f"{len(uploaded_files)} file tersimpan.", icon="📂")
                st.rerun()

        st.markdown("**Daftar File Tersimpan**")
        daftar_file = d.get("files", [])
        if not daftar_file:
            st.caption("Belum ada file yang ditambahkan.")
        else:
            for item in reversed(daftar_file):
                fid = item["id"]
                fpath = UPLOAD_DIR / item.get("stored_name", "")
                meta_parts = [format_ukuran(item.get("size", 0))]
                if item.get("note"):
                    meta_parts.append(item["note"])

                st.markdown('<div class="file-row">', unsafe_allow_html=True)
                st.markdown(
                    f'<p class="file-name">📄 {html.escape(item.get("original_name", "file"))}</p>'
                    f'<p class="file-meta">{" · ".join(html.escape(p) for p in meta_parts)}</p>',
                    unsafe_allow_html=True,
                )
                if fpath.exists() and fpath.suffix.lower() in IMAGE_EXTENSIONS:
                    st.image(str(fpath), width="stretch")

                col_dl, col_rm = st.columns(2)
                if fpath.exists():
                    col_dl.download_button(
                        "Unduh",
                        data=fpath.read_bytes(),
                        file_name=item.get("original_name", "file"),
                        key=f"dl_{fid}",
                        width="stretch",
                    )
                else:
                    col_dl.caption("File hilang")

                col_rm.button(
                    "Hapus",
                    key=f"rm_{fid}",
                    width="stretch",
                    on_click=hapus_file_lampiran,
                    args=(fid,),
                )
                st.markdown('</div>', unsafe_allow_html=True)


def show_goal(g: dict):
    pct = min(g["saved"] / g["target"], 1.0) if g["target"] else 0
    tenggat = "Tanpa tenggat" if g["bulan"] == BULAN[0] else f'Tenggat {g["bulan"]} {g["tahun"]}'
    sisa = max(g["target"] - g["saved"], 0)
    gid = g["id"]

    with st.container(key=f"goal_{gid}"):
        st.markdown(f'<p class="gtitle">{g["icon"]} {html.escape(g["name"])}</p>', unsafe_allow_html=True)
        st.markdown(f'<p class="gsub">Target {rp(g["target"])} · {tenggat}</p>', unsafe_allow_html=True)
        st.progress(pct)
        st.markdown(f'<p class="gprog">{rp(g["saved"])} terkumpul · {int(pct * 100)}%</p>', unsafe_allow_html=True)
        if sisa == 0:
            st.markdown('<p class="ghint">Target tercapai! 🎉</p>', unsafe_allow_html=True)
        else:
            st.markdown(f'<p class="ghint">Kurang {rp(sisa)} lagi dari target.</p>', unsafe_allow_html=True)

        tampilkan_ai(st, g, rp, BULAN)

        st.text_input(
            "Nominal",
            placeholder="contoh: 50.000",
            key=f"inp_{gid}",
            label_visibility="collapsed",
            on_change=cb_format,
            args=(f"inp_{gid}",),
        )
        c1, c2 = st.columns(2)
        c1.button("Isi", key=f"isi_{gid}", type="primary", width="stretch", on_click=cb_isi, args=(gid,))
        c2.button("Tarik", key=f"tarik_{gid}", width="stretch", on_click=cb_tarik_goal, args=(gid,))

        if st.session_state.confirm_del == gid:
            st.markdown(
                '<p class="ghint">Yakin hapus? Dana di goals ini kembali ke dompet.</p>',
                unsafe_allow_html=True,
            )
            d1, d2 = st.columns(2)
            d1.button(
                "Ya, hapus",
                key=f"yes_{gid}",
                type="primary",
                width="stretch",
                on_click=cb_delete,
                args=(gid,),
            )
            d2.button("Batal", key=f"no_{gid}", width="stretch", on_click=cb_cancel_delete)
        else:
            st.button("Hapus goals", key=f"del_{gid}", width="stretch", on_click=cb_ask_delete, args=(gid,))


def show_new_goal_form():
    with st.expander("+ Buat Goals Baru"):
        st.text_input("Nama goals", placeholder="contoh: Laptop baru", key="new_name")
        st.text_input(
            "Target (Rp)",
            placeholder="contoh: 5.000.000",
            key="new_target",
            on_change=cb_format,
            args=("new_target",),
        )
        c1, c2 = st.columns(2)
        bulan_pilihan = c1.selectbox("Bulan tenggat", BULAN, key="new_bulan")
        c2.selectbox("Tahun tenggat", TAHUN, key="new_tahun", disabled=(bulan_pilihan == BULAN[0]))
        st.selectbox("Ikon", IKON, key="new_icon")
        st.button("Simpan Goals", type="primary", width="stretch", on_click=cb_new_goal)


def show_app():
    d = S()
    if not d.get("name", "").strip():
        st.session_state.entered = False
        show_welcome()
        return

    total = sum(g["saved"] for g in d["goals"])

    show_header(d)
    show_profile_and_files(d)

    st.markdown(
        f'<div class="sum"><p class="lbl">Total terkumpul di semua goals</p>'
        f'<p class="big">{rp(total)}</p>'
        f'<p class="lbl">Saldo dompet (simulasi)</p>'
        f'<p class="mid">{rp(d["wallet"])}</p></div>',
        unsafe_allow_html=True,
    )

    st.text_input(
        "Nominal dompet",
        placeholder="contoh: 100.000",
        key="inp_wallet",
        label_visibility="collapsed",
        on_change=cb_format,
        args=("inp_wallet",),
    )
    c1, c2 = st.columns(2)
    c1.button("Top up", type="primary", width="stretch", on_click=cb_topup)
    c2.button("Tarik", width="stretch", on_click=cb_tarik)
    st.button("Tarik semua saldo (jadi Rp 0)", width="stretch", on_click=cb_tarik_semua)

    if not d["goals"]:
        st.info("Belum ada goals. Buat satu dulu, yuk!")
    for g in d["goals"]:
        show_goal(g)
    show_new_goal_form()


# ---------- Main ----------
if "data" not in st.session_state:
    st.session_state.data = load()
    st.session_state.entered = False
    st.session_state.name_in = st.session_state.data.get("name", "")
    st.session_state.confirm_del = None
    st.session_state.avatar_version = 0
    st.session_state.file_version = 0
    st.session_state.welcome_avatar_version = 0

if st.session_state.entered:
    show_app()
else:
    show_welcome()