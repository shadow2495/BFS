# app.py
import streamlit as st
import requests
import os
import io
import base64
from datetime import datetime
import pandas as pd
import plotly.express as px

# =============================
# Config & helpers
# =============================
BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
PAGE_TITLE = "🌊 Blockchain File Sharing"
st.set_page_config(page_title=PAGE_TITLE, layout="wide", page_icon="🌊")

# Session-state defaults
if "token" not in st.session_state:
    st.session_state.token = None
if "username" not in st.session_state:
    st.session_state.username = ""
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "page" not in st.session_state:
    st.session_state.page = "login"
if "favorites" not in st.session_state:
    st.session_state.favorites = set()
if "files_cache" not in st.session_state:
    st.session_state.files_cache = []  # cached files list
if "history_cache" not in st.session_state:
    st.session_state.history_cache = []


def api_headers():
    headers = {}
    if st.session_state.token:
        headers["Authorization"] = f"Bearer {st.session_state.token}"
    return headers


def api_get(path, params=None):
    try:
        resp = requests.get(f"{BACKEND_URL}{path}", headers=api_headers(), params=params, timeout=20)
        return resp
    except Exception as e:
        st.error(f"Network error: {e}")
        return None


def api_post(path, data=None, files=None, json=None):
    try:
        resp = requests.post(f"{BACKEND_URL}{path}", headers=api_headers(), data=data, files=files, json=json, timeout=60)
        return resp
    except Exception as e:
        st.error(f"Network error: {e}")
        return None


def human_size(num_bytes):
    # simple helper to format bytes
    for unit in ["B", "KB", "MB", "GB"]:
        if num_bytes < 1024:
            return f"{num_bytes:.1f} {unit}"
        num_bytes /= 1024
    return f"{num_bytes:.1f} TB"


# =============================
# AUTH: Register / Login / Logout
# =============================
def register_ui():
    st.header("Create an account")
    col1, col2 = st.columns(2)
    with col1:
        new_username = st.text_input("Username", key="reg_user")
    with col2:
        new_email = st.text_input("Email (optional)", key="reg_email")
    pw1 = st.text_input("Password", type="password", key="reg_pw1")
    pw2 = st.text_input("Repeat Password", type="password", key="reg_pw2")

    if st.button("Register", use_container_width=True):
        if not new_username or not pw1:
            st.error("Please provide username and password.")
            return
        if pw1 != pw2:
            st.error("Passwords do not match.")
            return
        payload = {"username": new_username, "password": pw1}
        if new_email:
            payload["email"] = new_email
        resp = api_post("/register", json=payload)
        if resp is None:
            return
        if resp.status_code in (200, 201):
            st.success("Account created! Please login.")
            st.session_state.page = "login"
        else:
            try:
                st.error(f"Register failed: {resp.json()}")
            except Exception:
                st.error(f"Register failed: {resp.text}")


def login_ui():
    st.markdown("<h1 style='color:#0077b6'>🔐 Login</h1>", unsafe_allow_html=True)
    col1, col2 = st.columns([1, 1])
    with col1:
        username = st.text_input("Username", key="login_user")
    with col2:
        password = st.text_input("Password", type="password", key="login_pw")

    st.markdown(" ")
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        if st.button("Login", use_container_width=True):
            if not username or not password:
                st.error("Please fill both fields")
                return
            resp = api_post("/login", json={"username": username, "password": password})
            if resp is None:
                return
            if resp.status_code == 200:
                try:
                    data = resp.json()
                    token = data.get("access_token") or data.get("token") or data.get("accessToken")
                    if not token:
                        st.error("Login failed: no token returned.")
                        return
                    st.session_state.token = token
                    st.session_state.username = username
                    st.session_state.logged_in = True
                    st.success("Login successful")
                    # fetch profile
                    st.session_state.page = "profile"
                    st.experimental_rerun()
                except Exception as e:
                    st.error(f"Login response parse error: {e}")
            else:
                try:
                    st.error(resp.json())
                except Exception:
                    st.error(resp.text)

    st.markdown("---")
    st.write("Don't have an account?")
    if st.button("Create an account"):
        st.session_state.page = "register"
        st.experimental_rerun()


def logout():
    st.session_state.token = None
    st.session_state.username = ""
    st.session_state.logged_in = False
    st.session_state.page = "login"
    st.experimental_rerun()


# =============================
# Profile page
# =============================
def fetch_profile():
    resp = api_get("/me")
    if resp and resp.status_code == 200:
        try:
            return resp.json()
        except:
            return None
    return None


def profile_page():
    # Sidebar nav
    st.sidebar.markdown(f"### 🌊 Welcome, **{st.session_state.username}**")
    if st.sidebar.button("📁 Dashboard"):
        st.session_state.page = "dashboard"
        st.experimental_rerun()
    if st.sidebar.button("🚪 Logout"):
        logout()

    st.markdown("<h1 style='color:#023e8a'>👤 Profile</h1>", unsafe_allow_html=True)
    st.markdown("---")

    profile = fetch_profile()
    if profile:
        display_name = profile.get("display_name") or profile.get("username") or st.session_state.username
        joined = profile.get("created_at") or profile.get("member_since") or datetime.now().isoformat()
        email = profile.get("email", f"{st.session_state.username}@blockshare.io")
        role = profile.get("role", "User")
    else:
        display_name = st.session_state.username
        joined = datetime.now().isoformat()
        email = f"{st.session_state.username}@blockshare.io"
        role = "User"

    col1, col2 = st.columns([1, 3])
    with col1:
        st.image("https://cdn-icons-png.flaticon.com/512/3135/3135715.png", width=160)
    with col2:
        st.subheader(display_name)
        st.write(f"**Email:** {email}")
        st.write(f"**Role:** {role}")
        st.write(f"**Joined:** {joined[:10]}")

    st.markdown("---")
    st.subheader("📊 Quick stats")
    # Try to compute from cached files
    files = get_files_cached()
    user_files = [f for f in files if f.get("uploader") == st.session_state.username]
    total_files = len(user_files)
    total_size = sum([f.get("size", 0) for f in user_files])
    colA, colB, colC = st.columns(3)
    colA.metric("Files uploaded", total_files)
    colB.metric("Total size", human_size(total_size))
    colC.metric("Favorites", len(st.session_state.favorites))

    st.markdown("---")
    st.write("Recent activity")
    recent = sorted(user_files, key=lambda x: x.get("uploaded_at", ""), reverse=True)[:5]
    if not recent:
        st.info("No recent uploads.")
    else:
        for f in recent:
            st.write(f"- {f.get('name')} — {f.get('uploaded_at')} — `{f.get('ipfs_hash')}`")


# =============================
# Files caching + utilities
# =============================
def get_files_cached(force=False):
    if st.session_state.files_cache and not force:
        return st.session_state.files_cache
    resp = api_get("/files")
    if resp is None:
        return []
    if resp.status_code == 200:
        try:
            data = resp.json()
            # normalize entries into dicts if backend returns tuples
            normalized = []
            for item in data:
                if isinstance(item, dict):
                    normalized.append(item)
                elif isinstance(item, (list, tuple)):
                    # best-effort mapping (id, name, ipfs_hash, type, uploaded_at, uploader, size)
                    normalized.append({
                        "id": item[0] if len(item) > 0 else None,
                        "name": item[1] if len(item) > 1 else None,
                        "ipfs_hash": item[2] if len(item) > 2 else None,
                        "type": item[3] if len(item) > 3 else None,
                        "uploaded_at": item[4] if len(item) > 4 else None,
                        "uploader": item[5] if len(item) > 5 else None,
                        "size": item[6] if len(item) > 6 else 0
                    })
                else:
                    # unknown format
                    pass
            st.session_state.files_cache = normalized
            return normalized
        except Exception as e:
            st.error(f"Failed to parse files: {e}")
            return []
    else:
        try:
            st.error(resp.json())
        except:
            st.error(resp.text)
        return []


# =============================
# File preview & download helpers
# =============================
def fetch_ipfs_content(ipfs_hash):
    try:
        url = f"https://ipfs.io/ipfs/{ipfs_hash}"
        resp = requests.get(url, timeout=30)
        if resp.status_code == 200:
            return resp.content
        else:
            return None
    except Exception:
        return None


def show_file_card(f):
    # f is a dict with keys: id,name,ipfs_hash,type,uploaded_at,uploader,size
    st.markdown("### " + (f.get("name") or "Unnamed"))
    cols = st.columns([1, 3])
    with cols[0]:
        # preview small thumbnails for images
        ft = (f.get("type") or "").lower()
        if ft in ("png", "jpg", "jpeg", "gif"):
            st.image(f"https://ipfs.io/ipfs/{f['ipfs_hash']}", width=180)
        elif ft == "pdf":
            st.markdown(f"[📄 View PDF on IPFS](https://ipfs.io/ipfs/{f['ipfs_hash']})")
        else:
            st.write(f"Type: {ft.upper()}")

    with cols[1]:
        st.write(f"**ID:** {f.get('id')}")
        st.write(f"**IPFS:** `{f.get('ipfs_hash')}`")
        st.write(f"**Uploader:** {f.get('uploader')}")
        st.write(f"**Uploaded at:** {f.get('uploaded_at')}")
        st.write(f"**Size:** {human_size(f.get('size', 0))}")
        c1, c2, c3 = st.columns([1, 1, 1])
        with c1:
            # Download button: fetch content and allow download client-side
            if st.button("⬇️ Download", key=f"download_{f.get('ipfs_hash')}"):
                content = fetch_ipfs_content(f.get("ipfs_hash"))
                if content:
                    st.download_button("Download file", data=content, file_name=f.get("name") or f"{f.get('ipfs_hash')}", mime=None)
                else:
                    st.error("Failed to fetch content from IPFS.")
        with c2:
            if f.get("ipfs_hash") in st.session_state.favorites:
                if st.button("★ Unfavorite", key=f"fav_un_{f.get('ipfs_hash')}"):
                    st.session_state.favorites.discard(f.get("ipfs_hash"))
                    st.success("Removed from favorites")
            else:
                if st.button("☆ Favorite", key=f"fav_{f.get('ipfs_hash')}"):
                    st.session_state.favorites.add(f.get("ipfs_hash"))
                    st.success("Added to favorites")
        with c3:
            if st.button("🔗 Verify", key=f"verify_{f.get('ipfs_hash')}"):
                # call backend verify endpoint
                resp = api_post("/verify", json={"ipfs_hash": f.get("ipfs_hash")})
                if resp is None:
                    pass
                elif resp.status_code == 200:
                    try:
                        out = resp.json()
                        valid = out.get("valid")
                        tx = out.get("tx_info", {})
                        if valid:
                            st.success("✅ Verified on-chain")
                            st.write(tx)
                        else:
                            st.warning("⚠️ Not found or mismatch on-chain")
                    except Exception as e:
                        st.error("Verify response parse error: " + str(e))
                else:
                    st.error("Verify failed: " + resp.text)
    st.divider()


# =============================
# Analytics
# =============================
def analytics_panel(files):
    st.markdown("### 📈 Analytics")
    if not files:
        st.info("No data to show analytics.")
        return

    df = pd.DataFrame(files)
    # try to ensure uploaded_at is datetime
    if "uploaded_at" in df.columns:
        try:
            df["uploaded_at_parsed"] = pd.to_datetime(df["uploaded_at"])
        except:
            df["uploaded_at_parsed"] = pd.to_datetime(df["uploaded_at"], errors="coerce")

    # Uploads over time
    time_df = df.dropna(subset=["uploaded_at_parsed"]).copy()
    if not time_df.empty:
        time_df["date"] = time_df["uploaded_at_parsed"].dt.date
        uploads_per_day = time_df.groupby("date").size().reset_index(name="uploads")
        fig = px.bar(uploads_per_day, x="date", y="uploads", title="Uploads Over Time")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No timestamped uploads to build time-series.")

    # File type breakdown
    if "type" in df.columns:
        type_counts = df["type"].fillna("unknown").value_counts().reset_index()
        type_counts.columns = ["type", "count"]
        fig2 = px.pie(type_counts, names="type", values="count", title="File Type Breakdown")
        st.plotly_chart(fig2, use_container_width=True)

    # Top uploaders
    if "uploader" in df.columns:
        uploader_counts = df["uploader"].fillna("unknown").value_counts().reset_index().head(10)
        uploader_counts.columns = ["uploader", "count"]
        fig3 = px.bar(uploader_counts, x="uploader", y="count", title="Top Uploaders")
        st.plotly_chart(fig3, use_container_width=True)


# =============================
# Dashboard: Upload / Files / History / Verify / Favorites
# =============================
def dashboard_page():
    st.sidebar.markdown(f"### 🌊 {st.session_state.username}")
    if st.sidebar.button("👤 Profile"):
        st.session_state.page = "profile"
        st.experimental_rerun()
    if st.sidebar.button("🚪 Logout"):
        logout()

    st.markdown("<h1 style='color:#023e8a'>📁 File Dashboard</h1>", unsafe_allow_html=True)
    st.caption("Upload files to IPFS and record transactions on-chain. Use tabs to navigate Upload / Files / History / Verify / Favorites.")

    tabs = st.tabs(["📤 Upload", "📂 Files", "🕓 History", "🔎 Verify", "★ Favorites", "📊 Analytics"])

    # ---------------- Upload tab ----------------
    with tabs[0]:
        st.subheader("Upload a file")
        with st.form("upload_form", clear_on_submit=False):
            uploaded = st.file_uploader("Choose file to upload", accept_multiple_files=False, key="uploader")
            file_type = st.text_input("File type (e.g. pdf, png, txt)", key="upload_type")
            description = st.text_area("Description (optional)")
            submitted = st.form_submit_button("Upload to IPFS & Record on-chain")
            if submitted:
                if not uploaded or not file_type:
                    st.error("Please provide a file and file type.")
                else:
                    # prepare multipart
                    bytes_data = uploaded.getvalue()
                    files = {"file": (uploaded.name, io.BytesIO(bytes_data))}
                    data = {"file_type": file_type, "description": description}
                    with st.spinner("Uploading and recording transaction..."):
                        resp = api_post("/upload", data=data, files=files)
                        if resp is None:
                            st.error("No response from backend.")
                        elif resp.status_code in (200, 201):
                            try:
                                out = resp.json()
                                st.success("Uploaded successfully!")
                                st.write("IPFS Hash:", out.get("ipfs_hash"))
                                st.write("Transaction Hash:", out.get("tx_hash"))
                                # clear cache so new file appears
                                st.session_state.files_cache = []
                            except Exception:
                                st.success("Upload OK but couldn't parse response.")
                        else:
                            try:
                                st.error(resp.json())
                            except:
                                st.error(resp.text)

    # ---------------- Files tab ----------------
    with tabs[1]:
        st.subheader("All Files")
        top_bar_col1, top_bar_col2, top_bar_col3 = st.columns([2, 1, 1])
        with top_bar_col1:
            q = st.text_input("🔍 Search by name / type / uploader", key="search_q")
        with top_bar_col2:
            ft_filter = st.selectbox("Filter by type", options=["All", "pdf", "png", "jpg", "txt", "unknown"], index=0)
        with top_bar_col3:
            if st.button("🔄 Refresh"):
                st.session_state.files_cache = []
        files = get_files_cached()
        # Filter by search
        filtered = files
        if q:
            q_low = q.lower()
            filtered = [f for f in filtered if q_low in (f.get("name") or "").lower() or q_low in (f.get("type") or "").lower() or q_low in (f.get("uploader") or "").lower()]
        if ft_filter and ft_filter != "All":
            filtered = [f for f in filtered if (f.get("type") or "").lower() == ft_filter.lower()]

        if not filtered:
            st.info("No files found.")
        else:
            for f in sorted(filtered, key=lambda x: x.get("uploaded_at") or "", reverse=True):
                show_file_card(f)

    # ---------------- History tab ----------------
    with tabs[2]:
        st.subheader("Transaction History")
        st.info("All blockchain transactions related to your account (or all transactions if admin).")
        # try the /history/<username> first
        username = st.session_state.username
        resp = api_get(f"/history/{username}")
        if resp and resp.status_code == 200:
            try:
                history = resp.json()
                st.session_state.history_cache = history
            except:
                history = st.session_state.history_cache
        else:
            history = st.session_state.history_cache

        if not history:
            st.warning("No history found.")
        else:
            for h in sorted(history, key=lambda x: x.get("timestamp", ""), reverse=True):
                st.write(f"- **{h.get('filename')}** — {h.get('timestamp')} — tx: `{h.get('tx_hash')}` — ipfs: `{h.get('ipfs_hash')}`")

    # ---------------- Verify tab ----------------
    with tabs[3]:
        st.subheader("Verify a file")
        ipfs_in = st.text_input("Paste IPFS hash to verify", key="verify_ipfs")
        if st.button("Verify on-chain"):
            if not ipfs_in:
                st.error("Enter an IPFS hash.")
            else:
                resp = api_post("/verify", json={"ipfs_hash": ipfs_in})
                if resp is None:
                    pass
                elif resp.status_code == 200:
                    out = resp.json()
                    if out.get("valid"):
                        st.success("✅ This IPFS hash is recorded on-chain.")
                        st.json(out.get("tx_info", {}))
                    else:
                        st.warning("⚠️ No on-chain record found for this IPFS hash.")
                else:
                    st.error("Verify failed: " + resp.text)

    # ---------------- Favorites tab ----------------
    with tabs[4]:
        st.subheader("★ Favorites")
        if not st.session_state.favorites:
            st.info("No favorites yet. Mark a file as Favorite from the Files tab.")
        else:
            favs = list(st.session_state.favorites)
            files = get_files_cached()
            fav_files = [f for f in files if f.get("ipfs_hash") in favs]
            for f in fav_files:
                show_file_card(f)

    # ---------------- Analytics tab ----------------
    with tabs[5]:
        st.subheader("Analytics")
        files = get_files_cached()
        analytics_panel(files)


# =============================
# Router
# =============================
def main():
    # Top header
    st.markdown(
        """
        <div style="display:flex; align-items:center; gap:16px;">
            <div style="font-size:28px">🌊</div>
            <div>
                <h2 style="margin:0; color:#0077b6">Blockchain File Sharing</h2>
                <div style="color:#023e8a">IPFS + Ethereum — upload, verify, analyze</div>
            </div>
        </div>
        """, unsafe_allow_html=True
    )
    st.markdown("---")

    if not st.session_state.logged_in:
        if st.session_state.page == "register":
            register_ui()
        else:
            login_ui()
    else:
        if st.session_state.page == "profile":
            profile_page()
        else:
            # default to dashboard
            st.session_state.page = "dashboard"
            dashboard_page()


if __name__ == "__main__":
    main()

