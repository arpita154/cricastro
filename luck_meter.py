"""
LUCK METER — Superstition-Powered Match Day Luck Engine
Calculates the user's real-time cosmic luck score based on
physical environment, ritual compliance, and personal cosmic data.
"""

import streamlit as st
import plotly.graph_objects as go
from datetime import date, datetime

# ── Zodiac Data ───────────────────────────────────────────────────────────────
ZODIAC_SIGNS = [
    ("Capricorn",   (12, 22), (1,  19), "♑", "Earth"),
    ("Aquarius",    (1,  20), (2,  18), "♒", "Air"),
    ("Pisces",      (2,  19), (3,  20), "♓", "Water"),
    ("Aries",       (3,  21), (4,  19), "♈", "Fire"),
    ("Taurus",      (4,  20), (5,  20), "♉", "Earth"),
    ("Gemini",      (5,  21), (6,  20), "♊", "Air"),
    ("Cancer",      (6,  21), (7,  22), "♋", "Water"),
    ("Leo",         (7,  23), (8,  22), "♌", "Fire"),
    ("Virgo",       (8,  23), (9,  22), "♍", "Earth"),
    ("Libra",       (9,  23), (10, 22), "♎", "Air"),
    ("Scorpio",     (10, 23), (11, 21), "♏", "Water"),
    ("Sagittarius", (11, 22), (12, 21), "♐", "Fire"),
    ("Capricorn",   (12, 22), (12, 31), "♑", "Earth"),
]

ELEMENT_COMPAT = {
    "Fire":  {"Fire": 90, "Air": 80,  "Earth": 40, "Water": 30},
    "Earth": {"Earth": 90, "Water": 80, "Fire": 40, "Air": 30},
    "Air":   {"Air": 90, "Fire": 80,  "Water": 40, "Earth": 30},
    "Water": {"Water": 90, "Earth": 80, "Air": 40, "Fire": 30},
}

# IPL Team Captains with birth dates (month, day) and zodiac
TEAM_CAPTAINS = {
    "Chennai Super Kings":       {"name": "MS Dhoni",         "dob": (7, 7),   "sign": "Cancer",      "elem": "Water", "emoji": "🦁"},
    "Mumbai Indians":            {"name": "Rohit Sharma",     "dob": (4, 30),  "sign": "Taurus",      "elem": "Earth", "emoji": "🔵"},
    "Royal Challengers Bangalore":{"name": "Virat Kohli",     "dob": (11, 5),  "sign": "Scorpio",     "elem": "Water", "emoji": "🔴"},
    "Delhi Capitals":            {"name": "Rishabh Pant",     "dob": (10, 4),  "sign": "Libra",       "elem": "Air",   "emoji": "🔵"},
    "Kolkata Knight Riders":     {"name": "Shreyas Iyer",     "dob": (2, 6),   "sign": "Aquarius",    "elem": "Air",   "emoji": "🟣"},
    "Sunrisers Hyderabad":       {"name": "Pat Cummins",      "dob": (5, 8),   "sign": "Taurus",      "elem": "Earth", "emoji": "🟠"},
    "Rajasthan Royals":          {"name": "Sanju Samson",     "dob": (11, 11), "sign": "Scorpio",     "elem": "Water", "emoji": "🩷"},
    "Kings XI Punjab":           {"name": "Shikhar Dhawan",   "dob": (12, 5),  "sign": "Sagittarius", "elem": "Fire",  "emoji": "🔴"},
}

JERSEY_NUMBERS = {
    "Chennai Super Kings":        {7: "MS Dhoni", 18: "Ambati Rayudu", 8: "Ruturaj"},
    "Mumbai Indians":             {45: "Rohit Sharma", 33: "KL Rahul", 63: "Jasprit Bumrah"},
    "Royal Challengers Bangalore":{18: "Virat Kohli", 12: "Faf du Plessis", 19: "Glenn Maxwell"},
    "Delhi Capitals":             {17: "Rishabh Pant", 42: "Axar Patel", 77: "David Warner"},
    "Kolkata Knight Riders":      {7: "Shreyas Iyer", 10: "Sunil Narine", 29: "Andre Russell"},
    "Sunrisers Hyderabad":        {30: "Pat Cummins", 14: "Mayank Agarwal", 7: "Heinrich Klaasen"},
    "Rajasthan Royals":           {9: "Sanju Samson", 25: "Jos Buttler", 45: "Shimron Hetmyer"},
    "Kings XI Punjab":            {25: "Shikhar Dhawan", 4: "Jonny Bairstow", 63: "Kagiso Rabada"},
}


def get_zodiac(month: int, day: int) -> tuple:
    for name, start, end, symbol, element in ZODIAC_SIGNS:
        sm, sd = start
        em, ed = end
        if (month == sm and day >= sd) or (month == em and day <= ed):
            return name, symbol, element
    return "Capricorn", "♑", "Earth"


def zodiac_compat_score(elem1: str, elem2: str) -> int:
    return ELEMENT_COMPAT.get(elem1, {}).get(elem2, 50)


# ── Scoring helpers ───────────────────────────────────────────────────────────
SEAT_SCORES = {
    "Center Couch Cushion 🛋️":  62,
    "Floor (Cross-Legged) 🧘":   88,
    "Left Corner Armchair 🪑":   45,
    "Pacing Near the TV 🚶":     76,
    "Standing on One Leg 🦩":    99,
}

JERSEY_SCORES = {
    "Freshly Washed 🧼 (Low Luck)":           22,
    "Unwashed for 2 Matches 😅 (Medium Luck)": 65,
    "Unwashed for 3+ Matches 🔥 (High Luck)":  91,
    "Inside-Out 🔄 (Emergency Luck Mode)":     100,
    "Not Wearing It 😢 (Cosmic Forfeit)":        5,
}

COHABIT_SCORES = {
    "Watching Alone 🧘 (Pure Focus)":                     85,
    "With a Fellow Supporter 🤝 (Shared Aura)":            90,
    "With a Rival Team Fan 😤 (Negative Vibe Field)":      10,
    "With Family Who Keeps Asking Who's Winning 😩":       40,
    "With a Pet Who Predicts Outcomes 🐱":                  95,
}

BODY_LANG_SCORES = {
    "Fingers Crossed Continuously 🤞":           28,
    "Legs Crossed in Specific Geometry ✖️":       24,
    "Refusing to Look During Free Hit 🙈":        30,
    "Holding Breath During Last Ball 😮‍💨":          35,
    "Whispering Secret Team Chant 🗣️":            22,
}

LUCK_TIERS = [
    (0,  20,  "COSMICALLY CURSED",  "#ff2d78", "💀", "The stars have abandoned you. Unplug the TV."),
    (20, 40,  "BADLY HEXED",        "#ff6b35", "😰", "A shadow of bad karma hangs over your living room."),
    (40, 55,  "MILDLY JINXED",      "#ffaa00", "😬", "The universe is undecided. Proceed with caution."),
    (55, 68,  "NEUTRALLY VIBING",   "#d0b0ff", "😐", "Neither blessed nor cursed. Mid-tier energy."),
    (68, 80,  "LUCK IS STIRRING",   "#00b8d4", "✨", "Something cosmic is aligning in your favour."),
    (80, 92,  "POWERFULLY BLESSED", "#00e6c8", "🌟", "The stars are aligned. Your team can feel it."),
    (92, 101, "COSMIC DEITY MODE",  "#a020f0", "🔮", "You are the 12th player. Victory is pre-written."),
]


def get_tier(score: float) -> tuple:
    for lo, hi, label, color, emoji, desc in LUCK_TIERS:
        if lo <= score < hi:
            return label, color, emoji, desc
    return LUCK_TIERS[-1][2], LUCK_TIERS[-1][3], LUCK_TIERS[-1][4], LUCK_TIERS[-1][5]


# ── Gauge chart ───────────────────────────────────────────────────────────────
def make_gauge(score: float, color: str) -> go.Figure:
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        number={"font": {"color": color, "family": "Orbitron, monospace", "size": 36},
                "suffix": ""},
        gauge={
            "axis": {
                "range": [0, 100],
                "tickcolor": "rgba(160,60,255,0.4)",
                "tickfont": {"color": "rgba(160,120,255,0.5)", "size": 9},
            },
            "bar": {"color": color, "thickness": 0.25},
            "bgcolor": "rgba(10,2,35,0)",
            "borderwidth": 0,
            "steps": [
                {"range": [0,  20],  "color": "rgba(255,45,120,0.15)"},
                {"range": [20, 40],  "color": "rgba(255,107,53,0.12)"},
                {"range": [40, 55],  "color": "rgba(255,170,0,0.10)"},
                {"range": [55, 68],  "color": "rgba(160,100,255,0.10)"},
                {"range": [68, 80],  "color": "rgba(0,184,212,0.12)"},
                {"range": [80, 92],  "color": "rgba(0,230,200,0.15)"},
                {"range": [92, 100], "color": "rgba(160,32,240,0.18)"},
            ],
            "threshold": {
                "line": {"color": color, "width": 3},
                "thickness": 0.75,
                "value": score,
            },
        },
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": "#d0b0ff"},
        margin=dict(l=20, r=20, t=20, b=10),
        height=240,
    )
    return fig


# ── CSS ───────────────────────────────────────────────────────────────────────
LUCK_CSS = """
<style>
.luck-header {
    text-align: center;
    margin-bottom: 1.75rem;
}
.luck-title-big {
    font-family: 'Orbitron', monospace;
    font-size: 1.6rem;
    font-weight: 900;
    letter-spacing: 5px;
    color: #fff;
    text-shadow: 0 0 15px #a020f0, 0 0 30px rgba(160,32,240,0.5);
    margin-bottom: 0.4rem;
}
.luck-subtitle {
    font-family: 'Rajdhani', sans-serif;
    font-size: 0.85rem;
    letter-spacing: 3px;
    color: rgba(180,150,255,0.6);
    text-transform: uppercase;
}
.luck-section {
    font-family: 'Orbitron', monospace;
    font-size: 0.7rem;
    letter-spacing: 4px;
    text-transform: uppercase;
    margin-bottom: 0.75rem;
    padding-left: 0.6rem;
}
.sec-env   { color: #00e6c8; text-shadow: 0 0 8px rgba(0,230,200,0.7); border-left: 3px solid #00e6c8; }
.sec-ritual{ color: #ff2d78; text-shadow: 0 0 8px rgba(255,45,120,0.7); border-left: 3px solid #ff2d78; }
.sec-cosmic{ color: #a020f0; text-shadow: 0 0 8px rgba(160,32,240,0.8); border-left: 3px solid #a020f0; }

.luck-card {
    background: rgba(10,2,35,0.78);
    border-radius: 16px;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1.5rem;
    position: relative;
    overflow: hidden;
}
.luck-card.env-card    { border: 1px solid rgba(0,230,200,0.3); }
.luck-card.ritual-card { border: 1px solid rgba(255,45,120,0.3); }
.luck-card.cosmic-card { border: 1px solid rgba(160,32,240,0.3); }

.luck-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
}
.env-card::before    { background: linear-gradient(90deg, transparent, #00e6c8, transparent); }
.ritual-card::before { background: linear-gradient(90deg, transparent, #ff2d78, transparent); }
.cosmic-card::before { background: linear-gradient(90deg, transparent, #a020f0, transparent); }

.score-pill {
    display: inline-block;
    border-radius: 20px;
    padding: 0.18rem 0.7rem;
    font-family: 'Orbitron', monospace;
    font-size: 0.68rem;
    letter-spacing: 2px;
    margin-left: 0.5rem;
    vertical-align: middle;
}
.pill-env    { background: rgba(0,230,200,0.15); color: #00e6c8; border: 1px solid rgba(0,230,200,0.4); }
.pill-ritual { background: rgba(255,45,120,0.12); color: #ff2d78; border: 1px solid rgba(255,45,120,0.35); }
.pill-cosmic { background: rgba(160,32,240,0.15); color: #c060ff; border: 1px solid rgba(160,32,240,0.4); }

.verdict-box {
    text-align: center;
    padding: 2rem 1.5rem;
    border-radius: 20px;
    background: rgba(10,2,35,0.92);
    position: relative;
    overflow: hidden;
    margin-top: 0.5rem;
}
.verdict-box::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, #a020f0, #ff2d78, #00e6c8, transparent);
}
.verdict-emoji { font-size: 3rem; margin-bottom: 0.5rem; display: block; }
.verdict-tier {
    font-family: 'Orbitron', monospace;
    font-size: 1.3rem;
    font-weight: 900;
    letter-spacing: 4px;
    margin-bottom: 0.6rem;
}
.verdict-desc {
    font-family: 'Rajdhani', sans-serif;
    font-size: 1rem;
    letter-spacing: 1px;
    color: rgba(200,170,255,0.75);
    max-width: 400px;
    margin: 0 auto 1rem;
    line-height: 1.6;
}
.score-breakdown {
    display: flex;
    justify-content: center;
    gap: 1.5rem;
    flex-wrap: wrap;
    margin-top: 1.2rem;
}
.score-mini {
    text-align: center;
    padding: 0.5rem 0.9rem;
    border-radius: 10px;
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(160,60,255,0.2);
}
.score-mini-val {
    font-family: 'Orbitron', monospace;
    font-size: 1.1rem;
    font-weight: 700;
}
.score-mini-label {
    font-family: 'Rajdhani', sans-serif;
    font-size: 0.65rem;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: rgba(160,120,255,0.55);
}
.zodiac-compat-row {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 1rem;
    padding: 1rem;
    background: rgba(160,32,240,0.08);
    border: 1px solid rgba(160,32,240,0.2);
    border-radius: 12px;
    margin-top: 0.75rem;
    flex-wrap: wrap;
}
.zodiac-chip {
    font-family: 'Orbitron', monospace;
    font-size: 0.75rem;
    letter-spacing: 1px;
    text-align: center;
}
.zc-teal { color: #00e6c8; }
.zc-pink { color: #ff2d78; }
.zc-arrow { color: rgba(160,32,240,0.6); font-size: 1.2rem; }
.compat-bar-wrap {
    width: 100%;
    max-width: 300px;
    margin: 0 auto;
}
.compat-bar-bg {
    height: 6px;
    background: rgba(255,255,255,0.05);
    border-radius: 3px;
    overflow: hidden;
    margin-top: 0.4rem;
}
.karma-tip {
    font-family: 'Rajdhani', sans-serif;
    font-size: 0.75rem;
    color: rgba(160,120,255,0.5);
    letter-spacing: 1px;
    margin-top: 0.3rem;
    font-style: italic;
}

/* Override streamlit widget labels */
[data-testid="stSelectbox"] label,
[data-testid="stSlider"] label,
[data-testid="stMultiSelect"] label,
[data-testid="stDateInput"] label,
[data-testid="stNumberInput"] label {
    font-family: 'Rajdhani', sans-serif !important;
    font-size: 0.82rem !important;
    font-weight: 600 !important;
    letter-spacing: 2px !important;
    text-transform: uppercase !important;
    color: rgba(180,150,255,0.8) !important;
}
[data-testid="stSlider"] .stSlider div[data-testid] {
    color: #a020f0 !important;
}
</style>
"""


# ── Main render ───────────────────────────────────────────────────────────────
def render():
    st.markdown(LUCK_CSS, unsafe_allow_html=True)

    st.markdown("""
    <div class="luck-header">
        <div class="luck-title-big">🍀 LUCK METER</div>
        <div class="luck-subtitle">Superstition-Powered · Match Day Cosmic Calibration</div>
    </div>
    """, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════
    #  SECTION 1 — Physical Environment
    # ══════════════════════════════════════════════════════
    st.markdown('<div class="luck-section sec-env">📡 Section 1 · Physical Environment Metrics</div>',
                unsafe_allow_html=True)
    st.markdown('<div class="luck-card env-card">', unsafe_allow_html=True)

    seat = st.selectbox(
        "🛋️ Seating Coordinate — Your Position in the Room",
        list(SEAT_SCORES.keys()),
        help="Every superstitious fan knows the couch position is load-bearing."
    )
    remote_dist = st.slider(
        "📺 Remote Control Anchor — Distance from Right Hand (cm)",
        min_value=0, max_value=120, value=15, step=5,
        help="Karma multiplier. Under 10 cm = maximum cosmic control."
    )
    cohabit = st.selectbox(
        "👥 Room Co-habitants — Who Else is Present?",
        list(COHABIT_SCORES.keys()),
        help="The vibe field is a shared resource."
    )
    st.markdown('</div>', unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════
    #  SECTION 2 — Ritual & Attire Compliance
    # ══════════════════════════════════════════════════════
    st.markdown('<div class="luck-section sec-ritual">🧿 Section 2 · Ritual & Attire Compliance</div>',
                unsafe_allow_html=True)
    st.markdown('<div class="luck-card ritual-card">', unsafe_allow_html=True)

    jersey = st.selectbox(
        "👕 Jersey Hygiene Index — Current State of Lucky Jersey",
        list(JERSEY_SCORES.keys()),
        index=2,
        help="Science has confirmed: washing removes luck."
    )
    chai_spill = st.slider(
        "☕ Chai Spillage Probability — How Close to the Edge is Your Cup? (%)",
        min_value=0, max_value=100, value=30, step=5,
        help="Cosmic fact: tea spilled right before a boundary is a known omen."
    )
    body_lang = st.multiselect(
        "🧘 Body Language Lock — Active Superstitions Right Now",
        list(BODY_LANG_SCORES.keys()),
        default=["Fingers Crossed Continuously 🤞"],
        help="Each active ritual stacks your luck. Choose wisely."
    )
    st.markdown('</div>', unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════
    #  SECTION 3 — Personal Cosmic Data
    # ══════════════════════════════════════════════════════
    st.markdown('<div class="luck-section sec-cosmic">🌌 Section 3 · Personal Cosmic Data</div>',
                unsafe_allow_html=True)
    st.markdown('<div class="luck-card cosmic-card">', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        user_dob = st.date_input(
            "🎂 Your Birthday — Birthright Activation",
            value=date(1995, 6, 15),
            min_value=date(1940, 1, 1),
            max_value=date(2010, 12, 31),
            help="Your zodiac sign will be matched against the team captain's."
        )
    with c2:
        fav_team = st.selectbox(
            "🏏 Your Favourite Team",
            list(TEAM_CAPTAINS.keys()),
            help="We'll fetch the captain's zodiac for compatibility analysis."
        )

    lucky_num = st.number_input(
        "🔢 Your Personal Lucky Number (1–99)",
        min_value=1, max_value=99, value=7, step=1,
        help="We check this against the current over number and player jersey numbers."
    )
    current_over = st.number_input(
        "📊 Current Over Number in Match (1–20)",
        min_value=1, max_value=20, value=10, step=1,
        help="The live over we're analysing for lucky number overlap."
    )
    st.markdown('</div>', unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════
    #  CALCULATE button
    # ══════════════════════════════════════════════════════
    calc = st.button("🍀 CALCULATE MY LUCK", key="luck_calc")

    if not calc:
        st.markdown("""
        <div style="text-align:center;font-family:'Rajdhani',sans-serif;font-size:0.8rem;
                    letter-spacing:2px;color:rgba(140,110,200,0.5);margin-top:0.5rem;">
            Fill in all three sections above and hit Calculate to reveal your cosmic luck score.
        </div>""", unsafe_allow_html=True)
        return

    # ══════════════════════════════════════════════════════
    #  SCORING ENGINE
    # ══════════════════════════════════════════════════════

    # --- Section 1 score ---
    seat_sc  = SEAT_SCORES[seat]
    # Remote karma: closer = higher score
    remote_sc = max(10, 100 - int(remote_dist * 0.75))
    cohabit_sc = COHABIT_SCORES[cohabit]
    env_score = round((seat_sc * 0.35 + remote_sc * 0.30 + cohabit_sc * 0.35), 1)

    # --- Section 2 score ---
    jersey_sc  = JERSEY_SCORES[jersey]
    # Chai spillage: moderate risk = good omen (peak at ~60%)
    chai_sc    = round(100 - abs(chai_spill - 60) * 1.4, 1)
    chai_sc    = max(0, min(100, chai_sc))
    body_sc    = min(100, sum(BODY_LANG_SCORES.get(b, 0) for b in body_lang) * 0.9 + 10)
    ritual_score = round((jersey_sc * 0.40 + chai_sc * 0.25 + body_sc * 0.35), 1)

    # --- Section 3 score ---
    # Zodiac
    user_sign, user_sym, user_elem = get_zodiac(user_dob.month, user_dob.day)
    captain     = TEAM_CAPTAINS[fav_team]
    cap_elem    = captain["elem"]
    cap_sign    = captain["sign"]
    zodiac_sc   = zodiac_compat_score(user_elem, cap_elem)

    # Lucky number overlap
    jersey_nums = JERSEY_NUMBERS.get(fav_team, {})
    lucky_matches = []
    if lucky_num == current_over:
        lucky_matches.append(f"matches current over #{current_over}")
    for num, player in jersey_nums.items():
        if num == lucky_num:
            lucky_matches.append(f"matches {player}'s jersey #{num}")
    lucky_sc = min(100, 40 + len(lucky_matches) * 30)

    cosmic_score = round((zodiac_sc * 0.60 + lucky_sc * 0.40), 1)

    # --- Final score (weighted) ---
    raw = env_score * 0.30 + ritual_score * 0.38 + cosmic_score * 0.32

    # Tiny chaos multiplier — because luck is inherently chaotic
    import hashlib, math
    chaos_seed = int(hashlib.md5(
        f"{seat}{jersey}{user_sign}{lucky_num}".encode()
    ).hexdigest(), 16) % 100
    chaos_bonus = math.sin(chaos_seed) * 4   # ±4 points of pure chaos
    final_score = round(min(100, max(0, raw + chaos_bonus)), 1)

    # ══════════════════════════════════════════════════════
    #  RESULTS
    # ══════════════════════════════════════════════════════
    tier_label, tier_color, tier_emoji, tier_desc = get_tier(final_score)

    # Gauge + Verdict side by side
    g_col, v_col = st.columns([1, 1.4])
    with g_col:
        fig = make_gauge(final_score, tier_color)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        st.markdown(f"""
        <div style="text-align:center;font-family:'Orbitron',monospace;font-size:0.65rem;
                    letter-spacing:3px;color:rgba(160,120,255,0.55);">COSMIC LUCK SCORE</div>
        """, unsafe_allow_html=True)

    with v_col:
        st.markdown(f"""
        <div class="verdict-box" style="border: 1px solid {tier_color}33;">
            <span class="verdict-emoji">{tier_emoji}</span>
            <div class="verdict-tier" style="color:{tier_color};
                 text-shadow: 0 0 15px {tier_color}, 0 0 30px {tier_color}55;">
                {tier_label}
            </div>
            <div class="verdict-desc">{tier_desc}</div>
            <div class="score-breakdown">
                <div class="score-mini">
                    <div class="score-mini-val" style="color:#00e6c8;">{env_score}</div>
                    <div class="score-mini-label">Environment</div>
                </div>
                <div class="score-mini">
                    <div class="score-mini-val" style="color:#ff2d78;">{ritual_score}</div>
                    <div class="score-mini-label">Ritual</div>
                </div>
                <div class="score-mini">
                    <div class="score-mini-val" style="color:#a020f0;">{cosmic_score}</div>
                    <div class="score-mini-label">Cosmic</div>
                </div>
                <div class="score-mini">
                    <div class="score-mini-val" style="color:{tier_color};">{final_score}</div>
                    <div class="score-mini-label">Total Luck</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # ── Zodiac Compatibility display ──
    compat_pct = zodiac_sc
    compat_color = "#00e6c8" if compat_pct >= 70 else ("#ffaa00" if compat_pct >= 45 else "#ff2d78")
    cap_info = TEAM_CAPTAINS[fav_team]

    st.markdown(f"""
    <div style="margin-top:1.25rem;">
        <div class="luck-section sec-cosmic" style="margin-bottom:0.6rem;">
            ♈ Zodiac Alignment · You vs {cap_info['name']}
        </div>
        <div class="zodiac-compat-row">
            <div class="zodiac-chip zc-teal">
                <div style="font-size:1.6rem;">{user_sym}</div>
                <div>{user_sign}</div>
                <div style="font-size:0.6rem;color:rgba(0,230,200,0.5);letter-spacing:1px;">{user_elem}</div>
            </div>
            <div class="zc-arrow">⚡</div>
            <div class="compat-bar-wrap" style="text-align:center;">
                <div style="font-family:'Orbitron',monospace;font-size:1.1rem;font-weight:700;
                            color:{compat_color};">{compat_pct}% Compatible</div>
                <div class="compat-bar-bg">
                    <div style="height:100%;width:{compat_pct}%;
                                background:linear-gradient(90deg,{compat_color},rgba(160,32,240,0.5));
                                border-radius:3px;"></div>
                </div>
                <div class="karma-tip">
                    {user_elem} + {cap_elem} — {"Cosmic Allies" if compat_pct >= 70 else ("Neutral Forces" if compat_pct >= 45 else "Elemental Friction")}
                </div>
            </div>
            <div class="zc-arrow">⚡</div>
            <div class="zodiac-chip zc-pink">
                <div style="font-size:1.6rem;">{cap_info['emoji']}</div>
                <div>{cap_info['sign']}</div>
                <div style="font-size:0.6rem;color:rgba(255,45,120,0.5);letter-spacing:1px;">{cap_info['elem']}</div>
                <div style="font-size:0.55rem;color:rgba(200,150,255,0.5);margin-top:0.2rem;">{cap_info['name']}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Lucky Number Report ──
    st.markdown(f"""
    <div style="margin-top:1.25rem;">
        <div class="luck-section sec-env" style="margin-bottom:0.6rem;">
            🔢 Lucky Number #{lucky_num} — Cosmic Overlap Scan
        </div>
        <div class="luck-card env-card" style="padding:1rem 1.4rem;">
    """, unsafe_allow_html=True)

    if lucky_matches:
        for m in lucky_matches:
            st.markdown(f"""
            <div style="font-family:'Rajdhani',sans-serif;font-size:0.95rem;letter-spacing:1px;
                        color:#00e6c8;padding:0.3rem 0;border-bottom:1px solid rgba(0,230,200,0.1);">
                ✦ Your lucky number <strong style="color:#fff;">#{lucky_num}</strong> {m}
            </div>""", unsafe_allow_html=True)
        st.markdown(f"""
        <div style="font-family:'Orbitron',monospace;font-size:0.72rem;letter-spacing:2px;
                    color:#00e6c8;margin-top:0.75rem;text-shadow:0 0 8px rgba(0,230,200,0.6);">
            ⚡ LUCKY NUMBER ACTIVATED — +{len(lucky_matches)*30} LUCK POINTS
        </div>""", unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style="font-family:'Rajdhani',sans-serif;font-size:0.9rem;letter-spacing:1px;
                    color:rgba(200,150,150,0.7);">
            ✗ Lucky number <strong>#{lucky_num}</strong> has no cosmic overlap with Over #{current_over}
            or any {fav_team} jersey number.<br>
            <span style="font-size:0.78rem;color:rgba(160,120,255,0.5);">
                Try a different over or check your lucky number.
            </span>
        </div>""", unsafe_allow_html=True)

    st.markdown('</div></div>', unsafe_allow_html=True)

    # ── Tip of the day ──
    tips = [
        "Tip: Never change your seating position after a six is hit.",
        "Tip: The remote should always face screen-side-up. Always.",
        "Tip: If you sneeze during a boundary, the luck is cancelled.",
        "Tip: Clockwise tea stirring = batting luck. Anti-clockwise = bowling luck.",
        "Tip: Do not talk about a no-ball until it is officially confirmed.",
        "Tip: If your phone dies during a match, it means the pitch is in your favour.",
    ]
    import random
    random.seed(int(final_score * 10))
    tip = random.choice(tips)
    st.markdown(f"""
    <div style="margin-top:1rem;text-align:center;font-family:'Rajdhani',sans-serif;
                font-size:0.78rem;letter-spacing:1px;color:rgba(140,110,180,0.55);
                font-style:italic;padding:0.75rem;border-top:1px solid rgba(160,32,240,0.15);">
        🌀 {tip}
    </div>""", unsafe_allow_html=True)
