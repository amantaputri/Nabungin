"""Nabungin - Tabungan digital mahasiswa (Python + Streamlit).

Jalankan:  streamlit run app.py
"""
import base64
import json
import time
from datetime import date
from pathlib import Path

import streamlit as st
from PIL import Image, ImageOps

APP_NAME = "Nabungin"
DATA_FILE = Path("data.json")
PHOTO_FILE = Path("foto_profil.jpg")
ICONS = ["🎯", "💻", "📱", "🏍️", "✈️", "🎓", "🎁", "🏠"]
BULAN = ["Tanpa tenggat", "Januari", "Februari", "Maret", "April", "Mei", "Juni",
         "Juli", "Agustus", "September", "Oktober", "November", "Desember"]

st.set_page_config(page_title=f"{APP_NAME} - Tabungan Mahasiswa", page_icon="🐷", layout="centered")

st.markdown("""
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] label {
    color: #ffffff !important;
}
<style>
.stApp{background:linear-gradient(160deg,#0b3d91 0%,#0a2a66 55%,#071a45 100%);}
[data-testid="stHeader"]{background:transparent;}
.block-container{max-width:460px;padding-top:2rem;}
.logo{font-size:3.6rem;width:110px;height:110px;margin:20px auto 18px;border-radius:32px;
  background:linear-gradient(135deg,#2563eb,#38bdf8);display:flex;align-items:center;
  justify-content:center;box-shadow:0 14px 32px rgba(37,99,235,.5);}
.center{text-align:center;color:#a9c4f0;}
.brand{font-size:2.8rem;font-weight:800;text-align:center;margin:4px 0 10px;
  background:linear-gradient(90deg,#fff,#7dd3fc);-webkit-background-clip:text;
  background-clip:text;color:transparent;}
.hrow{display:flex;align-items:center;gap:14px;margin-bottom:6px;}
.avatar{width:64px;height:64px;border-radius:50%;flex:none;font-size:1.9rem;
  background:linear-gradient(135deg,#2563eb,#38bdf8);border:2px solid rgba(255,255,255,.5);
  box-shadow:0 6px 16px rgba(37,99,235,.5);display:flex;align-items:center;justify-content:center;overflow:hidden;}
.avatar img{width:100%;height:100%;object-fit:cover;}
.hello{font-size:1.5rem;font-weight:700;color:#fff;}
.sum{background:linear-gradient(135deg,#2563eb 0%,#38bdf8 100%);border-radius:22px;
  padding:20px;margin:10px 0 14px;box-shadow:0 14px 32px rgba(37,99,235,.45);color:#fff;}
.sum .lbl{font-size:.85rem;opacity:.85;}
.sum .big{font-size:2rem;font-weight:700;}
.sum .mid{font-size:1.4rem;font-weight:700;}
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] label{color:#fff !important;}
</style>
""", unsafe_allow_html=True)


# ---------- Data ----------
def load() -> dict:
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            pass
    return {"name": "", "wallet": 0, "goals": []}


def save() -> None:
    DATA_FILE.write_text(json.dumps(S(), ensure_ascii=False, indent=2), encoding="utf-8")


def S() -> dict:
    return st.session_state.data


def rp(n) -> str:
    return "Rp " + f"{int(round(n)):,}".replace(",", ".")


def parse(text) -> int:
    digits = "".join(c for c in str(text) if c.isdigit())
    return int(digits) if digits else 0


def flash(kind: str, text: str) -> None:
    st.session_state.flash = (kind, text)


def find(gid: int) -> dict:
    return next(g for g in S()["goals"] if g["id"] == gid)


def months_left(g: dict):
    if not g.get("month") or not g.get("year"):
        return None
    t = date.today()
    return (g["year"] - t.year) * 12 + (g["month"] - t.month)


# ---------- Aksi (callback tombol) ----------
def cb_topup():
    v = parse(st.session_state.wal_amt)
    if v:
        S()["wallet"] += v
        save()
        st.session_state.wal_amt = ""


def cb_wallet_out():
    v = parse(st.session_state.wal_amt)
    if not v:
        return
    if v > S()["wallet"]:
        flash("warning", "Saldo dompet tidak cukup.")
        return
    S()["wallet"] -= v
    save()
    st.session_state.wal_amt = ""


def cb_wallet_zero():
    if S()["wallet"] == 0:
        flash("info", "Saldo dompet sudah Rp 0.")
        return
    S()["wallet"] = 0
    save()
    flash("success", "Saldo dompet sekarang Rp 0.")


def cb_fill(gid: int):
    key = f"amt_{gid}"
    v = parse(st.session_state[key])
    if not v:
        return
    if v > S()["wallet"]:
        flash("warning", "Saldo dompet kurang. Top up dulu ya.")
        return
    S()["wallet"] -= v
    find(gid)["saved"] += v
    save()
    st.session_state[key] = ""


def cb_take(gid: int):
    key = f"amt_{gid}"
    v = parse(st.session_state[key])
    g = find(gid)
    if not v:
        return
    if v > g["saved"]:
        flash("warning", "Dana di goals ini tidak cukup.")
        return
    g["saved"] -= v
    S()["wallet"] += v
    save()
    st.session_state[key] = ""


def cb_take_all(gid: int):
    g = find(gid)
    S()["wallet"] += g["saved"]
    g["saved"] = 0
    save()


def cb_ask_delete(gid: int):
    st.session_state.confirm_del = gid


def cb_cancel_delete():
    st.session_state.confirm_del = None


def cb_delete(gid: int):
    g = find(gid)
    S()["wallet"] += g["saved"]  # dana kembali ke dompet
    S()["goals"] = [x for x in S()["goals"] if x["id"] != gid]
    st.session_state.confirm_del = None
    save()


def cb_enter():
    S()["name"] = st.session_state.name_in.strip()
    save()
    st.session_state.entered = True


# ---------- Tampilan ----------
def avatar_html() -> str:
    if PHOTO_FILE.exists():
        b64 = base64.b64encode(PHOTO_FILE.read_bytes()).decode()
        return f'<div class="avatar"><img src="data:image/jpeg;base64,{b64}"></div>'
    return '<div class="avatar">🙂</div>'


def show_welcome():
    st.markdown(
        f'<div class="logo">🐷</div><div class="center">Selamat datang di</div>'
        f'<div class="brand">{APP_NAME}</div>'
        '<p class="center">Tabungan digital buat mahasiswa. Buat goals, isi sedikit demi sedikit, '
        "dan wujudkan impianmu.</p>",
        unsafe_allow_html=True,
    )
    st.text_input("Siapa nama panggilanmu?", value=S()["name"], max_chars=20,
                  placeholder="contoh: Dina", key="name_in")
    st.button("Masuk →" if S()["name"] else "Mulai Nabung →", type="primary",
              use_container_width=True, on_click=cb_enter)


def show_header():
    name = S()["name"]
    hello = f"Halo, {name} 👋" if name else APP_NAME
    st.markdown(f'<div class="hrow">{avatar_html()}<div class="hello">{hello}</div></div>',
                unsafe_allow_html=True)
    with st.expander("Ubah profil"):
        new_name = st.text_input("Nama panggilan", value=S()["name"], max_chars=20, key="name_edit")
        if new_name.strip() != S()["name"]:
            S()["name"] = new_name.strip()
            save()
            st.rerun()
        up = st.file_uploader("Ganti foto profil", type=["png", "jpg", "jpeg", "webp"],
                              key=f"photo_{st.session_state.up}")
        if up is not None:
            img = ImageOps.exif_transpose(Image.open(up)).convert("RGB")
            ImageOps.fit(img, (200, 200)).save(PHOTO_FILE, "JPEG", quality=85)
            st.session_state.up += 1
            st.rerun()
        if PHOTO_FILE.exists() and st.button("Hapus foto"):
            PHOTO_FILE.unlink()
            st.rerun()


def show_summary_and_wallet():
    total = sum(g["saved"] for g in S()["goals"])
    st.markdown(
        f'<div class="sum"><div class="lbl">Total terkumpul di semua goals</div>'
        f'<div class="big">{rp(total)}</div>'
        f'<div class="lbl" style="margin-top:14px">Saldo dompet (simulasi)</div>'
        f'<div class="mid">{rp(S()["wallet"])}</div></div>',
        unsafe_allow_html=True,
    )
    st.text_input("Nominal top up / tarik", key="wal_amt", placeholder="contoh: 100.000")
    amt = parse(st.session_state.get("wal_amt", ""))
    if amt:
        st.caption(f"= {rp(amt)}")
    c1, c2 = st.columns(2)
    c1.button("Top up", type="primary", use_container_width=True, on_click=cb_topup)
    c2.button("Tarik", use_container_width=True, on_click=cb_wallet_out)
    st.button("Tarik semua saldo (jadi Rp 0)", use_container_width=True, on_click=cb_wallet_zero)


def show_goal(g: dict):
    gid = g["id"]
    with st.container(border=True):
        st.markdown(f"### {g['emo']} {g['name']}")
        st.caption(f"Target {rp(g['target'])}"
                   + (f" · Tenggat {BULAN[g['month']]} {g['year']}" if g.get("month") else ""))
        st.progress(min(1.0, g["saved"] / g["target"]))
        pct = min(100, int(g["saved"] / g["target"] * 100))
        st.write(f"**{rp(g['saved'])}** terkumpul · {pct}%")

        if g["saved"] >= g["target"]:
            st.success("🎉 Goals tercapai!")
            st.button("Tarik semua dana", key=f"all_{gid}", use_container_width=True,
                      on_click=cb_take_all, args=(gid,))
        else:
            sisa = g["target"] - g["saved"]
            ml = months_left(g)
            if ml is None:
                st.caption(f"Sisa {rp(sisa)} lagi.")
            elif ml > 0:
                st.caption(f"Nabung sekitar {rp(sisa / ml)} per bulan untuk capai target di {ml} bulan.")
            else:
                st.caption(f"Tenggat sudah lewat, sisa {rp(sisa)}.")
            st.text_input("Nominal", key=f"amt_{gid}", placeholder="contoh: 50.000",
                          label_visibility="collapsed")
            v = parse(st.session_state.get(f"amt_{gid}", ""))
            if v:
                st.caption(f"= {rp(v)}")
            a, b = st.columns(2)
            a.button("Isi", key=f"fill_{gid}", type="primary", use_container_width=True,
                     on_click=cb_fill, args=(gid,))
            b.button("Tarik", key=f"take_{gid}", use_container_width=True,
                     on_click=cb_take, args=(gid,))

        if st.session_state.confirm_del == gid:
            note = f" Dana {rp(g['saved'])} kembali ke dompet." if g["saved"] else ""
            st.warning(f"Yakin hapus goals ini?{note}")
            y, n = st.columns(2)
            y.button("Ya, hapus", key=f"yes_{gid}", type="primary", use_container_width=True,
                     on_click=cb_delete, args=(gid,))
            n.button("Batal", key=f"no_{gid}", use_container_width=True, on_click=cb_cancel_delete)
        else:
            st.button("Hapus goals", key=f"del_{gid}", use_container_width=True,
                      on_click=cb_ask_delete, args=(gid,))


def show_new_goal_form():
    with st.expander("+ Buat Goals Baru"):
        with st.form("new_goal", clear_on_submit=True):
            name = st.text_input("Nama goals", max_chars=30, placeholder="contoh: Laptop baru")
            target = st.text_input("Target (Rp)", placeholder="contoh: 5.000.000")
            c1, c2 = st.columns(2)
            month = c1.selectbox("Bulan tenggat", range(13), format_func=lambda i: BULAN[i])
            this_year = date.today().year
            year = c2.selectbox("Tahun tenggat", range(this_year, this_year + 31))
            emo = st.selectbox("Ikon", ICONS)
            if st.form_submit_button("Simpan Goals", type="primary", use_container_width=True):
                t = parse(target)
                if not name.strip() or not t:
                    flash("warning", "Isi nama dan target dulu ya.")
                else:
                    S()["goals"].append({
                        "id": int(time.time() * 1000), "name": name.strip(), "target": t,
                        "saved": 0, "month": month, "year": year if month else 0, "emo": emo,
                    })
                    save()
                st.rerun()


def show_app():
    show_header()
    if "flash" in st.session_state:
        kind, text = st.session_state.pop("flash")
        getattr(st, kind)(text)
    show_summary_and_wallet()
    if not S()["goals"]:
        st.info("Belum ada goals. Buat satu dulu, yuk!")
    for g in S()["goals"]:
        show_goal(g)
    show_new_goal_form()


# ---------- Main ----------
if "data" not in st.session_state:
    st.session_state.data = load()
    st.session_state.entered = False
    st.session_state.up = 0
    st.session_state.confirm_del = None

if st.session_state.entered:
    show_app()
else:
    show_welcome()