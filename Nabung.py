import html
import json
from pathlib import Path

import streamlit as st

st.set_page_config(
    page_title="Nabungin - Tabungan Digital Mahasiswa",
    page_icon="🐷",
    layout="centered",
)

DATA_FILE = Path("nabungin_data.json")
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
    font-size: 16px !important; /* cegah auto-zoom di iOS */
}

.stApp input::placeholder, .stApp textarea::placeholder {
    color: var(--ink-muted) !important;
    opacity: 1 !important;
}

/* Selectbox & menu dropdown (termasuk popover di luar .stApp) */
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

/* Kartu goals */
[class*="st-key-goal_"] {
    background: var(--card-bg);
    border: 1px solid var(--card-border);
    border-radius: 18px;
    padding: 16px;
    margin-bottom: 12px;
    backdrop-filter: blur(8px);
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

/* Kotak info (st.info) */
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

/* Layar depan (Welcome) ala aplikasi mobile */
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

/* Header & kartu ringkasan saldo */
.hrow {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 10px;
}

.avatar {
    width: 54px;
    height: 54px;
    border-radius: 50%;
    font-size: 1.65rem;
    background: linear-gradient(135deg, #2563eb, #38bdf8);
    border: 2px solid rgba(255, 255, 255, 0.55);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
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

/* Penyesuaian khusus layar HP kecil */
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


# ---------- Data ----------
def load() -> dict:
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            pass
    return {"name": "", "wallet": 5_000_000, "goals": [], "next_id": 1}


def save():
    try:
        DATA_FILE.write_text(json.dumps(S(), ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass


def S() -> dict:
    return st.session_state.data


def rp(n: int) -> str:
    return "Rp " + f"{int(n):,}".replace(",", ".")


def angka(teks: str) -> int:
    d = "".join(ch for ch in str(teks) if ch.isdigit())
    return int(d) if d else 0


def find(gid: int):
    for g in S()["goals"]:
        if g["id"] == gid:
            return g
    return None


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


# ---------- Tampilan halaman ----------
def show_welcome():
    st.markdown("""
    <div class="hero-card">
        <div class="pill-badge">✨ Tabungan Digital Mahasiswa</div>
        <p class="welcome">🐷 Nabungin</p>
        <p class="welcome-sub">Atur pos tabungan kuliah, laptop, atau liburan. Mulai dari nominal kecil dan pantau progresmu kapan saja.</p>
        <ul class="feature-list">
            <li>Pisahkan dana dompet dan target tabungan</li>
            <li>Pantau persentase dan sisa target secara langsung</li>
            <li>Nyaman dibuka di layar HP maupun laptop</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

    st.text_input("Siapa namamu?", placeholder="contoh: Raisa", key="name_in")
    st.button("Mulai Nabung →", type="primary", use_container_width=True, on_click=cb_enter)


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

        st.text_input(
            "Nominal",
            placeholder="contoh: 50.000",
            key=f"inp_{gid}",
            label_visibility="collapsed",
            on_change=cb_format,
            args=(f"inp_{gid}",),
        )
        c1, c2 = st.columns(2)
        c1.button("Isi", key=f"isi_{gid}", type="primary", use_container_width=True, on_click=cb_isi, args=(gid,))
        c2.button("Tarik", key=f"tarik_{gid}", use_container_width=True, on_click=cb_tarik_goal, args=(gid,))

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
                use_container_width=True,
                on_click=cb_delete,
                args=(gid,),
            )
            d2.button("Batal", key=f"no_{gid}", use_container_width=True, on_click=cb_cancel_delete)
        else:
            st.button("Hapus goals", key=f"del_{gid}", use_container_width=True, on_click=cb_ask_delete, args=(gid,))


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
        st.button("Simpan Goals", type="primary", use_container_width=True, on_click=cb_new_goal)


def show_app():
    d = S()
    total = sum(g["saved"] for g in d["goals"])

    st.markdown(
        f'<div class="hrow"><div class="avatar">😊</div>'
        f'<div class="hello">Halo, {html.escape(d["name"])}!</div></div>',
        unsafe_allow_html=True,
    )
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
    c1.button("Top up", type="primary", use_container_width=True, on_click=cb_topup)
    c2.button("Tarik", use_container_width=True, on_click=cb_tarik)
    st.button("Tarik semua saldo (jadi Rp 0)", use_container_width=True, on_click=cb_tarik_semua)

    if not d["goals"]:
        st.info("Belum ada goals. Buat satu dulu, yuk!")
    for g in d["goals"]:
        show_goal(g)
    show_new_goal_form()


# ---------- Main ----------
if "data" not in st.session_state:
    st.session_state.data = load()
    st.session_state.entered = bool(st.session_state.data.get("name"))
    st.session_state.confirm_del = None

if st.session_state.entered:
    show_app()
else:
    show_welcome()