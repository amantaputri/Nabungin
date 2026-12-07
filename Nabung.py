import json
import html
from pathlib import Path

import streamlit as st

st.set_page_config(page_title="Nabungin - Tabungan Digital Mahasiswa", page_icon="🐷", layout="centered")

DATA_FILE = Path("nabungin_data.json")
BULAN = ["Tanpa tenggat", "Januari", "Februari", "Maret", "April", "Mei", "Juni",
         "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
TAHUN = list(range(2026, 2037))
IKON = ["🎯", "✈️", "💻", "📱", "🎓", "🏠", "🚗", "🎮", "📚", "👟"]

# ---------- Tampilan ----------
st.markdown("""
<style>
.stApp{background:linear-gradient(160deg,#0b3d91 0%,#06255f 55%,#041a45 100%);}
header[data-testid="stHeader"]{background:transparent;}
.block-container{max-width:560px;padding-top:2rem;}

/* Semua teks umum putih */
.stApp p, .stApp span, .stApp label, .stApp li, .stApp h1, .stApp h2, .stApp h3,
[data-testid="stWidgetLabel"] p, [data-testid="stCaptionContainer"] p,
[data-testid="stMarkdownContainer"] p{color:#ffffff;}

/* Isi kolom input tetap gelap karena latarnya terang */
.stApp input, .stApp textarea{color:#111827 !important;background:#f8f8f6 !important;}
[data-baseweb="select"] *{color:#111827 !important;}

/* Tombol */
[data-testid="stBaseButton-primary"]{background:#c8374a;border:none;}
[data-testid="stBaseButton-primary"] p{color:#ffffff !important;}
[data-testid="stBaseButton-secondary"]{background:#ffffff;border:1px solid #d1d5db;}
[data-testid="stBaseButton-secondary"] p{color:#1f2937 !important;}

/* Kartu goals */
[class*="st-key-goal_"]{background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.55);
  border-radius:18px;padding:14px;}
.gtitle{font-size:1.5rem;font-weight:700;color:#ffffff;margin:0 0 2px 0;}
.gsub{font-size:.9rem;color:#dbeafe;margin:0 0 8px 0;}
.gprog{font-size:1.05rem;font-weight:700;color:#ffffff;margin:6px 0 2px 0;}
.ghint{font-size:.88rem;color:#dbeafe;margin:0 0 8px 0;}

/* Expander */
[data-testid="stExpander"]{background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.55);border-radius:14px;}
[data-testid="stExpander"] summary p{color:#ffffff !important;font-weight:600;}

/* Kotak info */
[data-testid="stAlert"]{background:#eaf2ff;}
[data-testid="stAlert"] p{color:#1e3a8a !important;}

/* Header dan ringkasan */
.hrow{display:flex;align-items:center;gap:14px;margin-bottom:6px;}
.avatar{width:64px;height:64px;border-radius:50%;font-size:1.9rem;
  background:linear-gradient(135deg,#2563eb,#38bdf8);border:2px solid rgba(255,255,255,.5);
  display:flex;align-items:center;justify-content:center;}
.hello{font-size:1.5rem;font-weight:700;color:#ffffff;}
.sum{background:linear-gradient(135deg,#2563eb 0%,#38bdf8 100%);border-radius:22px;
  padding:20px;margin:10px 0 14px 0;box-shadow:0 14px 32px rgba(37,99,235,.45);}
.sum .lbl{font-size:.85rem;color:#ffffff;opacity:.9;margin:0;}
.sum .big{font-size:2rem;font-weight:700;color:#ffffff;margin:0 0 8px 0;}
.sum .mid{font-size:1.4rem;font-weight:700;color:#ffffff;margin:0;}
.welcome{font-size:2.2rem;font-weight:800;color:#ffffff;margin-bottom:0;}
.welcome-sub{color:#dbeafe;margin-top:0;}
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
    S()["wallet"] = 0
    save()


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


def cb_ask_delete(gid: int):
    st.session_state.confirm_del = gid


def cb_cancel_delete():
    st.session_state.confirm_del = None


def cb_delete(gid: int):
    g = find(gid)
    if g:
        S()["wallet"] += g["saved"]  # dana kembali ke dompet
        S()["goals"] = [x for x in S()["goals"] if x["id"] != gid]
    st.session_state.confirm_del = None
    save()


def cb_new_goal():
    nama = st.session_state.get("new_name", "").strip()
    target = angka(st.session_state.get("new_target", ""))
    if not nama or target <= 0:
        st.toast("Isi nama goals dan target dengan benar.", icon="⚠️")
        return
    gid = S().get("next_id", 1)
    S()["next_id"] = gid + 1
    S()["goals"].append({
        "id": gid, "name": nama, "target": target, "saved": 0,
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
    st.markdown('<p class="welcome">🐷 Nabungin</p>', unsafe_allow_html=True)
    st.markdown('<p class="welcome-sub">Tabungan digital untuk mahasiswa. Buat goals, isi sedikit demi sedikit.</p>',
                unsafe_allow_html=True)
    st.text_input("Siapa namamu?", placeholder="contoh: Raisa", key="name_in")
    st.button("Masuk", type="primary", use_container_width=True, on_click=cb_enter)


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

        st.text_input("Nominal", placeholder="contoh: 50.000", key=f"inp_{gid}",
                      label_visibility="collapsed", on_change=cb_format, args=(f"inp_{gid}",))
        c1, c2 = st.columns(2)
        c1.button("Isi", key=f"isi_{gid}", type="primary", use_container_width=True, on_click=cb_isi, args=(gid,))
        c2.button("Tarik", key=f"tarik_{gid}", use_container_width=True, on_click=cb_tarik_goal, args=(gid,))

        if st.session_state.confirm_del == gid:
            st.markdown('<p class="ghint">Yakin hapus? Dana di goals ini kembali ke dompet.</p>',
                        unsafe_allow_html=True)
            d1, d2 = st.columns(2)
            d1.button("Ya, hapus", key=f"yes_{gid}", type="primary", use_container_width=True,
                      on_click=cb_delete, args=(gid,))
            d2.button("Batal", key=f"no_{gid}", use_container_width=True, on_click=cb_cancel_delete)
        else:
            st.button("Hapus goals", key=f"del_{gid}", use_container_width=True,
                      on_click=cb_ask_delete, args=(gid,))


def show_new_goal_form():
    with st.expander("+ Buat Goals Baru"):
        st.text_input("Nama goals", placeholder="contoh: Laptop baru", key="new_name")
        st.text_input("Target (Rp)", placeholder="contoh: 5.000.000", key="new_target",
                      on_change=cb_format, args=("new_target",))
        c1, c2 = st.columns(2)
        c1.selectbox("Bulan tenggat", BULAN, key="new_bulan")
        c2.selectbox("Tahun tenggat", TAHUN, key="new_tahun")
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

    st.text_input("Nominal dompet", placeholder="contoh: 100.000", key="inp_wallet",
                  label_visibility="collapsed", on_change=cb_format, args=("inp_wallet",))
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