import streamlit as st
import requests
import os
from datetime import datetime

# ======================
# CONFIGURATION
# ======================
BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
st.set_page_config(page_title="Blockchain File Sharing", layout="centered", page_icon="📁")

# ======================
# STYLES
# ======================
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .ilfus-header {
        text-align: center;
        padding: 10px;
    }
    .ilfus-logo {
        width: 80px;
    }
    .ilfus-title {
        font-size: 2.2rem;
        font-weight: 700;
        color: #0077b6;
    }
    .stButton>button {
        background-color: #0077b6;
        color: white;
        border-radius: 8px;
        border: none;
        height: 3rem;
        font-size: 1rem;
    }
    .stButton>button:hover {
        background-color: #0096c7;
        color: white;
    }
    </style>
""", unsafe_allow_html=True)

# ======================
# SESSION STATE
# ======================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""
if "page" not in st.session_state:
    st.session_state.page = "login"

# ======================
# GLOBAL HEADER
# ======================
def ilfus_header():
    col1, col2 = st.columns([1, 4])
    with col1:
        st.image("ilfus_logo.png", width=80)
    with col2:
        st.markdown("<h1 class='ilfus-title'>ILFUS — Decentralized File Sharing</h1>", unsafe_allow_html=True)
    st.markdown("---")

# ======================
# LOGIN PAGE
# ======================
def login_page():
    ilfus_header()

    # Removed the “🔐 Welcome to ILFUS” header
    st.image("ilfus_logo.png", width=160)
    st.markdown("<p style='text-align:center;'>Your secure blockchain-powered file sharing platform.</p>", unsafe_allow_html=True)

    username = st.text_input("👤 Username")
    password = st.text_input("🔑 Password", type="password")

    if st.button("Login", use_container_width=True):
        if username == "admin" and password == "1234":
            st.session_state.logged_in = True
            st.session_state.username = username
            st.session_state.page = "profile"
            st.success("✅ Login successful!")
            st.rerun()
        else:
            st.error("❌ Invalid credentials")

# ======================
# PROFILE PAGE
# ======================
def profile_page():
    ilfus_header()
    st.sidebar.title(f"🌊 Hello, {st.session_state.username}")
    st.sidebar.markdown("**Navigation**")
    if st.sidebar.button("🏠 Profile"):
        st.session_state.page = "profile"
        st.rerun()
    if st.sidebar.button("📁 Dashboard"):
        st.session_state.page = "dashboard"
        st.rerun()
    if st.sidebar.button("🚪 Logout"):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.session_state.page = "login"
        st.rerun()

    st.markdown("<h2 style='color:#023e8a;'>👤 Profile Dashboard</h2>", unsafe_allow_html=True)
    st.markdown("---")

    col1, col2 = st.columns([1, 2])
    with col1:
        st.image("https://cdn-icons-png.flaticon.com/512/9131/9131529.png", width=150)
    with col2:
        st.subheader("User Information")
        st.write(f"**Username:** {st.session_state.username}")
        st.write("**Account Type:** Admin")
        st.write(f"**Member Since:** {datetime.now().year - 1}")
        st.write(f"**Email:** {st.session_state.username}@ilfus.io")

    st.markdown("---")
    st.subheader("📊 Activity Summary")
    colA, colB, colC = st.columns(3)
    colA.metric("Files Uploaded", "8", "+2 this week")
    colB.metric("Total Size", "34 MB")
    colC.metric("Active Since", "2024")

    st.progress(70)
    st.caption("Storage usage: 70% of your current plan.")

# ======================
# DASHBOARD PAGE
# ======================
def file_dashboard():
    ilfus_header()
    st.sidebar.title(f"🌊 Hello, {st.session_state.username}")
    st.sidebar.markdown("**Navigation**")
    if st.sidebar.button("🏠 Profile"):
        st.session_state.page = "profile"
        st.rerun()
    if st.sidebar.button("🚪 Logout"):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.session_state.page = "login"
        st.rerun()

    st.markdown("<h2 style='color:#023e8a;'>📁 ILFUS File Dashboard</h2>", unsafe_allow_html=True)
    st.caption("Upload and share files securely on the ILFUS blockchain network.")

    tabs = st.tabs(["📤 Upload", "📂 Files", "🕓 History"])

    # Upload Tab
    with tabs[0]:
        st.subheader("Upload a File")
        uploaded = st.file_uploader("Choose a file to upload")
        file_type = st.text_input("File type (e.g. pdf, png, txt)")

        if uploaded and file_type:
            if st.button("Upload File", use_container_width=True):
                with st.spinner("⏳ Uploading to backend..."):
                    files = {"file": (uploaded.name, uploaded.getvalue())}
                    data = {"file_type": file_type}
                    try:
                        resp = requests.post(f"{BACKEND_URL}/upload", files=files, data=data)
                        if resp.ok:
                            result = resp.json()
                            st.success("✅ File successfully uploaded to ILFUS!")
                            st.write("**IPFS Hash:**", result.get("ipfs_hash"))
                            st.write("**Transaction Hash:**", result.get("tx_hash"))
                        else:
                            st.error(f"Upload failed: {resp.text}")
                    except Exception as e:
                        st.error(str(e))

    # Files Tab
    with tabs[1]:
        st.subheader("All Uploaded Files")
        if st.button("🔄 Refresh File List", use_container_width=True):
            try:
                resp = requests.get(f"{BACKEND_URL}/files")
                if resp.ok:
                    files = resp.json()
                    if not files:
                        st.info("No files uploaded yet.")
                    else:
                        for f in files:
                            with st.container():
                                st.markdown(f"""
                                **🆔 ID:** `{f[0]}`  
                                **📄 Name:** {f[1]}  
                                **🌐 IPFS:** [View on IPFS](https://ipfs.io/ipfs/{f[2]})  
                                **📦 Type:** {f[3]}  
                                **⏰ Uploaded:** {f[4]}  
                                **👤 Uploader:** {f[5]}  
                                """)
                                st.divider()
                else:
                    st.error("Failed to fetch files.")
            except Exception as e:
                st.error(str(e))

    # History Tab
    with tabs[2]:
        st.subheader("Transaction History")
        st.info("📜 View all past uploads and blockchain transaction records.")
        try:
            resp = requests.get(f"{BACKEND_URL}/history/{st.session_state.username}")
            if resp.ok:
                history = resp.json()
                if not history:
                    st.warning("No transaction history found.")
                else:
                    for h in history:
                        with st.container():
                            st.markdown(f"""
                            **📄 File:** {h['filename']}  
                            **🕓 Date:** {h['timestamp']}  
                            **💰 Tx Hash:** `{h['tx_hash']}`  
                            **🌐 IPFS:** [View](https://ipfs.io/ipfs/{h['ipfs_hash']})  
                            """)
                            st.divider()
            else:
                st.error("❌ Failed to fetch history data.")
        except Exception as e:
            st.error(f"Error loading history: {e}")


# MAIN ROUTER
# ======================
if not st.session_state.logged_in:
    login_page()
else:
    if st.session_state.page == "profile":
        profile_page()
    elif st.session_state.page == "dashboard":
        file_dashboard()
