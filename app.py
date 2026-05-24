import streamlit as st
import sklearn
import pandas as pd
import pickle
import chaos_charts as cc
import luck_meter as lm

st.set_page_config(
    page_title="CRICASTRO",
    page_icon="🔮",
    layout="wide"
)

pipe = pickle.load(open('pipe.pkl', 'rb'))

@st.cache_data(show_spinner=False)
def load_datasets():
    return cc.load_data()

# ── Global base styles (always injected) ──────────────────────────────────────
GLOBAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Rajdhani:wght@300;400;600;700&display=swap');

html, body, [data-testid="stAppViewContainer"] {
    background: #020010 !important;
}
[data-testid="stAppViewContainer"] {
    background: radial-gradient(ellipse at 20% 50%, #0d0030 0%, #020010 40%, #000820 100%) !important;
    font-family: 'Rajdhani', sans-serif !important;
}
[data-testid="stHeader"] { background: transparent !important; }
[data-testid="stDecoration"] { display: none; }
#MainMenu, footer, header { visibility: hidden; }

/* star field */
[data-testid="stAppViewContainer"]::before {
    content: '';
    position: fixed;
    top: 0; left: 0; right: 0; bottom: 0;
    background-image:
        radial-gradient(1px 1px at 10% 15%, rgba(255,255,255,0.6) 0%, transparent 100%),
        radial-gradient(1px 1px at 30% 40%, rgba(255,255,255,0.4) 0%, transparent 100%),
        radial-gradient(1px 1px at 50% 10%, rgba(255,255,255,0.5) 0%, transparent 100%),
        radial-gradient(1px 1px at 70% 60%, rgba(255,255,255,0.3) 0%, transparent 100%),
        radial-gradient(1px 1px at 85% 25%, rgba(255,255,255,0.6) 0%, transparent 100%),
        radial-gradient(1px 1px at 20% 75%, rgba(255,255,255,0.4) 0%, transparent 100%),
        radial-gradient(1px 1px at 60% 85%, rgba(255,255,255,0.5) 0%, transparent 100%),
        radial-gradient(1px 1px at 90% 90%, rgba(255,255,255,0.3) 0%, transparent 100%),
        radial-gradient(2px 2px at 45% 55%, rgba(180,100,255,0.4) 0%, transparent 100%),
        radial-gradient(2px 2px at 75% 35%, rgba(0,230,200,0.3) 0%, transparent 100%),
        radial-gradient(1px 1px at 15% 55%, rgba(255,255,255,0.5) 0%, transparent 100%),
        radial-gradient(1px 1px at 55% 30%, rgba(255,255,255,0.4) 0%, transparent 100%),
        radial-gradient(2px 2px at 80% 70%, rgba(255,45,120,0.3) 0%, transparent 100%),
        radial-gradient(1px 1px at 35% 80%, rgba(255,255,255,0.5) 0%, transparent 100%),
        radial-gradient(1px 1px at 65% 45%, rgba(255,255,255,0.3) 0%, transparent 100%);
    pointer-events: none;
    z-index: 0;
}

@keyframes pulse-glow {
    0%, 100% { opacity: 1; text-shadow: 0 0 10px #a020f0, 0 0 20px #a020f0, 0 0 40px #a020f0; }
    50%       { opacity: 0.85; text-shadow: 0 0 20px #a020f0, 0 0 40px #a020f0, 0 0 80px rgba(160,32,240,0.7); }
}
@keyframes orbit {
    from { transform: rotate(0deg) translateX(120px) rotate(0deg); }
    to   { transform: rotate(360deg) translateX(120px) rotate(-360deg); }
}
@keyframes float {
    0%, 100% { transform: translateY(0px); }
    50%       { transform: translateY(-12px); }
}
@keyframes spin-ring {
    from { transform: translate(-50%,-50%) rotate(0deg); }
    to   { transform: translate(-50%,-50%) rotate(360deg); }
}
</style>
"""

# ══════════════════════════════════════════════════════════
#  LOGIN PAGE
# ══════════════════════════════════════════════════════════
LOGIN_CSS = """
<style>
.block-container {
    padding-top: 0 !important;
    padding-bottom: 0 !important;
    max-width: 100% !important;
}

/* ── Login wrapper ── */
.login-page {
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 2rem;
    position: relative;
    z-index: 1;
}

/* ── Decorative orbit ring ── */
.orbit-ring {
    position: fixed;
    width: 500px;
    height: 500px;
    border: 1px solid rgba(160,32,240,0.15);
    border-radius: 50%;
    top: 50%;
    left: 50%;
    transform: translate(-50%,-50%);
    pointer-events: none;
    z-index: 0;
}
.orbit-ring::before {
    content: '✦';
    position: absolute;
    top: 50%;
    left: 50%;
    font-size: 1rem;
    color: #a020f0;
    animation: spin-ring 8s linear infinite;
}
.orbit-ring-2 {
    position: fixed;
    width: 700px;
    height: 700px;
    border: 1px dashed rgba(0,230,200,0.08);
    border-radius: 50%;
    top: 50%;
    left: 50%;
    transform: translate(-50%,-50%);
    pointer-events: none;
    z-index: 0;
}

/* ── Login card ── */
.login-card {
    background: rgba(10, 2, 35, 0.88);
    border: 1px solid rgba(160, 60, 255, 0.35);
    border-radius: 24px;
    padding: 3rem 2.5rem 2.5rem;
    width: 100%;
    max-width: 440px;
    position: relative;
    overflow: hidden;
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    box-shadow:
        0 0 0 1px rgba(160,32,240,0.1),
        0 0 60px rgba(160,32,240,0.15),
        0 30px 80px rgba(0,0,0,0.6);
    animation: float 6s ease-in-out infinite;
}

/* rainbow top border */
.login-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, #a020f0, #00e6c8, #ff2d78, #a020f0);
    background-size: 200% 100%;
    animation: border-slide 3s linear infinite;
}
@keyframes border-slide {
    from { background-position: 0% 0%; }
    to   { background-position: 200% 0%; }
}

/* glow orb behind card */
.login-card::after {
    content: '';
    position: absolute;
    width: 300px;
    height: 300px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(160,32,240,0.12) 0%, transparent 70%);
    top: -100px;
    right: -80px;
    pointer-events: none;
}

/* ── Brand logo ── */
.cricastro-logo {
    text-align: center;
    margin-bottom: 0.25rem;
}
.cricastro-logo .logo-icon {
    font-size: 3rem;
    display: block;
    margin-bottom: 0.5rem;
    filter: drop-shadow(0 0 12px rgba(160,32,240,0.8));
}
.cricastro-logo .logo-text {
    font-family: 'Orbitron', monospace;
    font-size: 2.4rem;
    font-weight: 900;
    letter-spacing: 6px;
    color: #fff;
    animation: pulse-glow 3s ease-in-out infinite;
}
.cricastro-logo .logo-text .cc-teal {
    color: #00e6c8;
    text-shadow: 0 0 12px #00e6c8, 0 0 30px rgba(0,230,200,0.5);
}
.cricastro-logo .logo-text .cc-pink {
    color: #ff2d78;
    text-shadow: 0 0 12px #ff2d78, 0 0 30px rgba(255,45,120,0.5);
}
.logo-tagline {
    text-align: center;
    font-family: 'Rajdhani', sans-serif;
    font-size: 0.72rem;
    letter-spacing: 4px;
    text-transform: uppercase;
    color: rgba(180,150,255,0.6);
    margin-bottom: 2rem;
}

/* ── Divider ── */
.login-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(160,32,240,0.4), transparent);
    margin: 1.5rem 0;
}

/* ── Input fields ── */
[data-testid="stTextInput"] label {
    font-family: 'Rajdhani', sans-serif !important;
    font-size: 0.78rem !important;
    font-weight: 600 !important;
    letter-spacing: 3px !important;
    text-transform: uppercase !important;
    color: rgba(160,120,255,0.8) !important;
}
[data-testid="stTextInput"] input {
    background: rgba(20, 5, 55, 0.85) !important;
    border: 1px solid rgba(160, 60, 255, 0.35) !important;
    border-radius: 12px !important;
    color: #e8d8ff !important;
    font-family: 'Rajdhani', sans-serif !important;
    font-size: 1rem !important;
    font-weight: 500 !important;
    padding: 0.6rem 1rem !important;
    transition: all 0.3s ease !important;
}
[data-testid="stTextInput"] input:focus {
    border-color: #a020f0 !important;
    box-shadow: 0 0 0 2px rgba(160,32,240,0.25), 0 0 15px rgba(160,32,240,0.3) !important;
    outline: none !important;
}
[data-testid="stTextInput"] input::placeholder {
    color: rgba(160,120,255,0.35) !important;
}

/* ── Login button ── */
[data-testid="stButton"] > button {
    width: 100% !important;
    background: linear-gradient(135deg, #5a0099, #a020f0 50%, #00c4b0) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.9rem 2rem !important;
    font-family: 'Orbitron', monospace !important;
    font-size: 0.95rem !important;
    font-weight: 700 !important;
    letter-spacing: 4px !important;
    cursor: pointer !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 0 25px rgba(160,32,240,0.55), 0 4px 20px rgba(0,0,0,0.4) !important;
    margin-top: 0.5rem !important;
}
[data-testid="stButton"] > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 0 40px rgba(160,32,240,0.85), 0 0 20px rgba(0,230,200,0.3), 0 8px 25px rgba(0,0,0,0.5) !important;
}

/* ── Error / success alerts ── */
[data-testid="stAlert"] {
    background: rgba(255, 45, 120, 0.1) !important;
    border: 1px solid rgba(255,45,120,0.35) !important;
    border-radius: 10px !important;
    color: #ff8ab4 !important;
    font-family: 'Rajdhani', sans-serif !important;
}

/* ── Hint text ── */
.login-hint {
    text-align: center;
    font-family: 'Rajdhani', sans-serif;
    font-size: 0.78rem;
    color: rgba(140,110,200,0.55);
    letter-spacing: 1px;
    margin-top: 1.25rem;
}
.login-hint span {
    color: rgba(0,230,200,0.65);
}

/* ── Feature pills ── */
.feature-pills {
    display: flex;
    gap: 0.5rem;
    justify-content: center;
    flex-wrap: wrap;
    margin-bottom: 1.75rem;
}
.pill {
    background: rgba(160,32,240,0.12);
    border: 1px solid rgba(160,32,240,0.3);
    border-radius: 20px;
    padding: 0.2rem 0.75rem;
    font-family: 'Rajdhani', sans-serif;
    font-size: 0.72rem;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: rgba(200,170,255,0.8);
}
</style>
"""

# ══════════════════════════════════════════════════════════
#  MAIN APP STYLES
# ══════════════════════════════════════════════════════════
MAIN_CSS = """
<style>
.block-container {
    padding-top: 0 !important;
    padding-bottom: 2rem !important;
    max-width: 960px !important;
}

/* ── Navbar ── */
.navbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.9rem 2rem;
    background: rgba(10, 0, 40, 0.88);
    border-bottom: 1px solid rgba(160,60,255,0.35);
    backdrop-filter: blur(14px);
    margin-bottom: 2rem;
    position: relative;
    z-index: 10;
}
.navbar-left { display: flex; align-items: center; gap: 1.2rem; }
.navbar-logo {
    font-family: 'Orbitron', monospace;
    font-size: 1.3rem;
    font-weight: 900;
    color: #fff;
    letter-spacing: 3px;
    text-shadow: 0 0 10px #a020f0, 0 0 25px #a020f0, 0 0 50px rgba(160,32,240,0.5);
    animation: pulse-glow 3s ease-in-out infinite;
}
.navbar-logo .teal { color: #00e6c8; text-shadow: 0 0 10px #00e6c8, 0 0 25px rgba(0,230,200,0.5); }
.navbar-logo .pink { color: #ff2d78; text-shadow: 0 0 10px #ff2d78; }
.navbar-tagline {
    font-family: 'Rajdhani', sans-serif;
    font-size: 0.72rem;
    color: rgba(180,150,255,0.6);
    letter-spacing: 3px;
    text-transform: uppercase;
    border-left: 1px solid rgba(160,32,240,0.4);
    padding-left: 1rem;
}
.navbar-right { display: flex; align-items: center; gap: 0.75rem; }
.nav-badge {
    background: linear-gradient(135deg, rgba(160,32,240,0.25), rgba(0,230,200,0.15));
    border: 1px solid rgba(160,32,240,0.45);
    border-radius: 20px;
    padding: 0.28rem 0.85rem;
    font-family: 'Orbitron', monospace;
    font-size: 0.62rem;
    color: #00e6c8;
    letter-spacing: 2px;
}
.nav-user {
    font-family: 'Rajdhani', sans-serif;
    font-size: 0.8rem;
    color: rgba(200,170,255,0.7);
    letter-spacing: 1px;
}
.nav-logout {
    background: rgba(255,45,120,0.1);
    border: 1px solid rgba(255,45,120,0.3);
    border-radius: 8px;
    padding: 0.25rem 0.7rem;
    font-family: 'Rajdhani', sans-serif;
    font-size: 0.75rem;
    color: #ff6a9b;
    cursor: pointer;
    letter-spacing: 1px;
}

/* ── Page nav tabs ── */
.page-nav {
    display: flex;
    gap: 0.5rem;
    margin-bottom: 1.75rem;
    border-bottom: 1px solid rgba(160,32,240,0.2);
    padding-bottom: 0;
}
.page-tab {
    font-family: 'Orbitron', monospace;
    font-size: 0.68rem;
    letter-spacing: 2px;
    text-transform: uppercase;
    padding: 0.55rem 1.2rem;
    border-radius: 8px 8px 0 0;
    cursor: pointer;
    border: 1px solid transparent;
    border-bottom: none;
    color: rgba(160,130,220,0.7);
    transition: all 0.25s ease;
}
.page-tab.active {
    background: rgba(160,32,240,0.18);
    border-color: rgba(160,32,240,0.4);
    color: #d0a0ff;
    text-shadow: 0 0 8px rgba(160,32,240,0.5);
}

/* ── Section headings ── */
.section-title {
    font-family: 'Orbitron', monospace;
    font-size: 0.72rem;
    letter-spacing: 4px;
    text-transform: uppercase;
    color: #a020f0;
    text-shadow: 0 0 8px rgba(160,32,240,0.8);
    margin-bottom: 0.75rem;
    padding-left: 0.6rem;
    border-left: 3px solid #a020f0;
}

/* ── Cards ── */
.cosmic-card {
    background: rgba(15,5,40,0.72);
    border: 1px solid rgba(160,60,255,0.22);
    border-radius: 16px;
    padding: 1.4rem;
    margin-bottom: 1.4rem;
    backdrop-filter: blur(8px);
    position: relative;
    overflow: hidden;
}
.cosmic-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, #a020f0, #00e6c8, #ff2d78, transparent);
}

/* ── Inputs ── */
[data-baseweb="select"] > div {
    background: rgba(20,5,50,0.9) !important;
    border: 1px solid rgba(160,60,255,0.4) !important;
    border-radius: 10px !important;
    color: #e0d0ff !important;
    font-family: 'Rajdhani', sans-serif !important;
    font-size: 1rem !important;
}
[data-baseweb="select"] > div:hover,
[data-baseweb="select"] > div:focus-within {
    border-color: #a020f0 !important;
    box-shadow: 0 0 12px rgba(160,32,240,0.4) !important;
}
[data-baseweb="select"] svg { fill: #a020f0 !important; }
[data-baseweb="popover"] {
    background: #0d0030 !important;
    border: 1px solid rgba(160,60,255,0.4) !important;
    border-radius: 10px !important;
}
[role="option"] { background: transparent !important; color: #d0c0ff !important; font-family: 'Rajdhani',sans-serif !important; }
[role="option"]:hover { background: rgba(160,32,240,0.2) !important; color: #fff !important; }

[data-testid="stNumberInput"] input {
    background: rgba(20,5,50,0.9) !important;
    border: 1px solid rgba(160,60,255,0.4) !important;
    border-radius: 10px !important;
    color: #e0d0ff !important;
    font-family: 'Rajdhani', sans-serif !important;
    font-size: 1.1rem !important;
    font-weight: 600 !important;
}
[data-testid="stNumberInput"] input:focus {
    border-color: #00e6c8 !important;
    box-shadow: 0 0 12px rgba(0,230,200,0.4) !important;
    outline: none !important;
}
[data-testid="stNumberInput"] button {
    background: rgba(160,32,240,0.15) !important;
    border-color: rgba(160,32,240,0.3) !important;
    color: #a020f0 !important;
}

[data-testid="stSelectbox"] label,
[data-testid="stNumberInput"] label {
    font-family: 'Rajdhani', sans-serif !important;
    font-size: 0.82rem !important;
    font-weight: 600 !important;
    letter-spacing: 2px !important;
    text-transform: uppercase !important;
    color: rgba(180,150,255,0.8) !important;
}

/* ── Buttons ── */
[data-testid="stButton"] > button {
    width: 100% !important;
    background: linear-gradient(135deg, #6a0daa, #a020f0, #00b8d4) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.85rem 2rem !important;
    font-family: 'Orbitron', monospace !important;
    font-size: 0.9rem !important;
    font-weight: 700 !important;
    letter-spacing: 3px !important;
    text-transform: uppercase !important;
    cursor: pointer !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 0 20px rgba(160,32,240,0.5), 0 4px 15px rgba(0,0,0,0.4) !important;
}
[data-testid="stButton"] > button:hover {
    box-shadow: 0 0 35px rgba(160,32,240,0.8), 0 0 15px rgba(0,230,200,0.4), 0 6px 20px rgba(0,0,0,0.5) !important;
    transform: translateY(-2px) !important;
}

/* ── Result section ── */
.result-container {
    background: rgba(10,0,35,0.92);
    border: 1px solid rgba(255,45,120,0.3);
    border-radius: 16px;
    padding: 2rem;
    text-align: center;
    position: relative;
    overflow: hidden;
}
.result-container::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, #ff2d78, #a020f0, #00e6c8, transparent);
}
.result-title {
    font-family: 'Orbitron', monospace;
    font-size: 0.72rem;
    letter-spacing: 5px;
    text-transform: uppercase;
    color: rgba(255,45,120,0.9);
    text-shadow: 0 0 10px rgba(255,45,120,0.6);
    margin-bottom: 1.5rem;
}
.team-result {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: rgba(160,32,240,0.08);
    border: 1px solid rgba(160,32,240,0.2);
    border-radius: 12px;
    padding: 1rem 1.5rem;
    margin: 0.75rem 0;
}
.team-name { font-family: 'Rajdhani',sans-serif; font-size: 1.1rem; font-weight: 700; color: #d0b0ff; letter-spacing: 1px; }
.team-percent { font-family: 'Orbitron',monospace; font-size: 2rem; font-weight: 900; }
.batting-percent { color: #00e6c8; text-shadow: 0 0 15px #00e6c8, 0 0 30px rgba(0,230,200,0.5); }
.bowling-percent { color: #ff2d78; text-shadow: 0 0 15px #ff2d78, 0 0 30px rgba(255,45,120,0.5); }
.vs-divider { font-family:'Orbitron',monospace; font-size:0.62rem; letter-spacing:3px; color:rgba(160,32,240,0.6); text-align:center; margin:0.25rem 0; }
.prob-bar-container { width:100%; height:8px; background:rgba(255,255,255,0.05); border-radius:4px; margin-top:1.5rem; overflow:hidden; }
.prob-bar-fill { height:100%; border-radius:4px; background:linear-gradient(90deg,#00e6c8,#a020f0,#ff2d78); box-shadow:0 0 10px rgba(160,32,240,0.6); }
</style>
"""

# ══════════════════════════════════════════════════════════
#  SESSION STATE INIT
# ══════════════════════════════════════════════════════════
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""
if "login_error" not in st.session_state:
    st.session_state.login_error = ""

# ══════════════════════════════════════════════════════════
#  DEMO CREDENTIALS  (any of these will work)
# ══════════════════════════════════════════════════════════
VALID_USERS = {
    "admin":    "cricastro",
    "demo":     "ipl2026",
    "guest":    "guest123",
}

# ══════════════════════════════════════════════════════════
#  ░░  LOGIN PAGE  ░░
# ══════════════════════════════════════════════════════════
def show_login():
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)
    st.markdown(LOGIN_CSS,  unsafe_allow_html=True)

    st.markdown("""
    <div class="orbit-ring"></div>
    <div class="orbit-ring-2"></div>
    """, unsafe_allow_html=True)

    # Centre the card using columns
    _, mid, _ = st.columns([1, 1.6, 1])
    with mid:
        st.markdown("""
        <div class="login-card">
            <div class="cricastro-logo">
                <span class="logo-icon">🔮</span>
                <div class="logo-text">
                    <span>CRIC</span><span class="cc-teal">A</span><span class="cc-pink">S</span><span>TRO</span>
                </div>
            </div>
            <div class="logo-tagline">Cricket · Cosmos · Intelligence</div>
            <div class="feature-pills">
                <span class="pill">🏏 IPL Oracle</span>
                <span class="pill">🌌 Chaos Charts</span>
                <span class="pill">⭐ Astro AI</span>
            </div>
            <div class="login-divider"></div>
        </div>
        """, unsafe_allow_html=True)

        username = st.text_input("Username", placeholder="Enter your username", key="login_user")
        password = st.text_input("Password", placeholder="Enter your password", type="password", key="login_pass")

        if st.session_state.login_error:
            st.error(st.session_state.login_error)

        login_clicked = st.button("⚡  ENTER THE UNIVERSE")

        st.markdown("""
        <div class="login-hint">
            Demo access → user: <span>demo</span> · pass: <span>ipl2026</span>
        </div>
        """, unsafe_allow_html=True)

    if login_clicked:
        u = username.strip().lower()
        p = password.strip()
        if u in VALID_USERS and VALID_USERS[u] == p:
            st.session_state.logged_in = True
            st.session_state.username  = username.strip()
            st.session_state.login_error = ""
            st.rerun()
        else:
            st.session_state.login_error = "⚠  Invalid credentials. Please try again."
            st.rerun()


# ══════════════════════════════════════════════════════════
#  ░░  MAIN APP  ░░
# ══════════════════════════════════════════════════════════
def show_main_app():
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)
    st.markdown(MAIN_CSS,   unsafe_allow_html=True)

    user_display = st.session_state.username or "guest"

    # ── Navbar ──
    st.markdown(f"""
    <div class="navbar">
        <div class="navbar-left">
            <div class="navbar-logo">
                🔮 CRIC<span class="teal">A</span><span class="pink">S</span>TRO
            </div>
            <div class="navbar-tagline">AI-Powered Match Intelligence</div>
        </div>
        <div class="navbar-right">
            <div class="nav-badge">LIVE PREDICTOR</div>
            <div class="nav-user">👤 {user_display}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Page selector ──
    page = st.radio(
        "",
        ["🏏  IPL Win Predictor", "🌌  Chaos Charts", "🍀  Luck Meter"],
        horizontal=True,
        key="page_nav",
        label_visibility="collapsed"
    )

    if page == "🏏  IPL Win Predictor":
        show_predictor()
    elif page == "🌌  Chaos Charts":
        show_chaos_charts()
    else:
        lm.render()

    # ── Logout at the bottom ──
    st.markdown("<br>", unsafe_allow_html=True)
    _, right = st.columns([5, 1])
    with right:
        if st.button("🚪 Logout"):
            st.session_state.logged_in = False
            st.session_state.username  = ""
            st.rerun()


# ══════════════════════════════════════════════════════════
#  IPL WIN PREDICTOR PAGE
# ══════════════════════════════════════════════════════════
def show_predictor():
    teams = sorted([
        'Sunrisers Hyderabad', 'Mumbai Indians', 'Royal Challengers Bangalore',
        'Kolkata Knight Riders', 'Kings XI Punjab', 'Chennai Super Kings',
        'Rajasthan Royals', 'Delhi Capitals'
    ])
    cities = sorted([
        'Hyderabad', 'Bangalore', 'Mumbai', 'Indore', 'Kolkata', 'Delhi',
        'Chandigarh', 'Jaipur', 'Chennai', 'Cape Town', 'Port Elizabeth',
        'Durban', 'Centurion', 'East London', 'Johannesburg', 'Kimberley',
        'Bloemfontein', 'Ahmedabad', 'Cuttack', 'Nagpur', 'Dharamsala',
        'Visakhapatnam', 'Pune', 'Raipur', 'Ranchi', 'Abu Dhabi',
        'Sharjah', 'Mohali', 'Bengaluru'
    ])

    st.markdown('<div class="section-title">⚡ Select Teams</div>', unsafe_allow_html=True)
    st.markdown('<div class="cosmic-card">', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        batting_team = st.selectbox('Batting Team', teams, key='bat')
    with c2:
        bowling_team = st.selectbox('Bowling Team', [t for t in teams if t != batting_team], key='bowl')
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-title">📍 Venue</div>', unsafe_allow_html=True)
    st.markdown('<div class="cosmic-card">', unsafe_allow_html=True)
    selected_city = st.selectbox('Match City', cities)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-title">📊 Match State</div>', unsafe_allow_html=True)
    st.markdown('<div class="cosmic-card">', unsafe_allow_html=True)
    target = st.number_input('Target Score', min_value=0, step=1)
    c3, c4, c5 = st.columns(3)
    with c3:
        score   = st.number_input('Current Score',   min_value=0, step=1)
    with c4:
        wickets = st.number_input('Wickets Lost',     min_value=0, max_value=9, step=1)
    with c5:
        overs   = st.number_input('Overs Completed',  min_value=0, max_value=20, step=1)
    st.markdown('</div>', unsafe_allow_html=True)

    if st.button('⚡ PREDICT WIN PROBABILITY'):
        if overs == 0:
            st.markdown("""
            <div class="result-container">
                <div class="result-title">⚠ Input Error</div>
                <p style="color:#ff2d78;font-family:'Rajdhani',sans-serif;font-size:1rem;letter-spacing:1px;">
                    Overs completed must be greater than 0.
                </p>
            </div>""", unsafe_allow_html=True)
        else:
            runs_left  = target - score
            balls_left = 120 - overs * 6
            wkts_rem   = 10 - wickets
            crr = score / overs
            rrr = (runs_left * 6) / balls_left if balls_left > 0 else 0

            df = pd.DataFrame({
                'batting_team': [batting_team], 'bowling_team': [bowling_team],
                'city': [selected_city], 'runs_left': [runs_left],
                'balls_left': [balls_left], 'wickets': [wkts_rem],
                'total_runs_x': [target], 'crr': [crr], 'rrr': [rrr]
            })
            result = pipe.predict_proba(df)
            bowl_p = round(result[0][0] * 100)
            bat_p  = round(result[0][1] * 100)

            st.markdown(f"""
            <div class="result-container">
                <div class="result-title">◈ Win Probability Forecast</div>
                <div class="team-result">
                    <div class="team-name">🏏 {batting_team}</div>
                    <div class="team-percent batting-percent">{bat_p}%</div>
                </div>
                <div class="vs-divider">— VS —</div>
                <div class="team-result">
                    <div class="team-name">🎯 {bowling_team}</div>
                    <div class="team-percent bowling-percent">{bowl_p}%</div>
                </div>
                <div class="prob-bar-container">
                    <div class="prob-bar-fill" style="width:{bat_p}%"></div>
                </div>
                <p style="font-family:'Rajdhani',sans-serif;font-size:0.75rem;letter-spacing:2px;
                          color:rgba(160,120,255,0.55);margin-top:0.75rem;text-transform:uppercase;">
                    Batting team share · {bat_p}% vs {bowl_p}%
                </p>
            </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════
#  CHAOS CHARTS PAGE
# ══════════════════════════════════════════════════════════
def show_chaos_charts():
    deliveries, matches = load_datasets()
    cc.render(deliveries, matches)


# ══════════════════════════════════════════════════════════
#  ROUTER
# ══════════════════════════════════════════════════════════
if not st.session_state.logged_in:
    show_login()
else:
    show_main_app()
