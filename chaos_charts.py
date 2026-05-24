"""
CHAOS CHARTS — Player Aura Comparison Engine
Computes batting, bowling, and match-impact stats from raw ball-by-ball data.
"""

import pandas as pd
import numpy as np
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px

# ── Cache heavy data loads ────────────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def load_data():
    d = pd.read_csv("deliveries.csv")
    m = pd.read_csv("matches.csv")
    return d, m


@st.cache_data(show_spinner=False)
def compute_batting_stats(deliveries: pd.DataFrame) -> pd.DataFrame:
    """Aggregate batting stats per player from ball-by-ball data."""
    # exclude super-overs
    df = deliveries[deliveries["is_super_over"] == 0].copy()

    # per-ball flags
    df["is_4"]    = (df["batsman_runs"] == 4).astype(int)
    df["is_6"]    = (df["batsman_runs"] == 6).astype(int)
    df["is_legal_ball"] = (~df["wide_runs"].astype(bool)).astype(int)

    # per-innings max score — pivot to get highest individual score
    innings_runs = df.groupby(["match_id", "inning", "batsman"])["batsman_runs"].sum().reset_index()
    hs = innings_runs.groupby("batsman")["batsman_runs"].max().rename("highest_score")

    agg = df.groupby("batsman").agg(
        total_runs   = ("batsman_runs",  "sum"),
        balls_faced  = ("is_legal_ball", "sum"),
        fours        = ("is_4",           "sum"),
        sixes        = ("is_6",           "sum"),
        innings      = ("match_id",       "nunique"),   # matches appeared in
    ).reset_index()

    # dismissals — rows where the player was dismissed
    dismissals = (
        df[df["player_dismissed"].notna()]
        .groupby("player_dismissed")
        .size()
        .reset_index(name="dismissals")
        .rename(columns={"player_dismissed": "batsman"})
    )
    agg = agg.merge(dismissals, on="batsman", how="left")
    agg["dismissals"] = agg["dismissals"].fillna(0)

    agg = agg.merge(hs, on="batsman", how="left")
    agg["highest_score"] = agg["highest_score"].fillna(0)

    agg["batting_avg"] = np.where(
        agg["dismissals"] > 0,
        agg["total_runs"] / agg["dismissals"],
        agg["total_runs"]
    )
    agg["strike_rate"] = np.where(
        agg["balls_faced"] > 0,
        agg["total_runs"] / agg["balls_faced"] * 100,
        0
    )
    agg["boundary_pct"] = np.where(
        agg["balls_faced"] > 0,
        (agg["fours"] + agg["sixes"]) / agg["balls_faced"] * 100,
        0
    )
    return agg.set_index("batsman")


@st.cache_data(show_spinner=False)
def compute_bowling_stats(deliveries: pd.DataFrame) -> pd.DataFrame:
    """Aggregate bowling stats per player."""
    df = deliveries[deliveries["is_super_over"] == 0].copy()

    # legal balls bowled (exclude wides)
    df["legal_ball"]   = (~df["wide_runs"].astype(bool)).astype(int)
    df["is_dot"]       = ((df["total_runs"] == 0) & (df["wide_runs"] == 0)).astype(int)

    agg = df.groupby("bowler").agg(
        balls_bowled  = ("legal_ball",  "sum"),
        runs_given    = ("total_runs",  "sum"),
        dot_balls     = ("is_dot",      "sum"),
        matches       = ("match_id",    "nunique"),
    ).reset_index()

    # wickets — dismissals credited to bowler (exclude run-outs, retired)
    not_bowler_wicket = {"run out", "retired hurt", "obstructing the field", "retired out"}
    wkts_df = df[
        df["player_dismissed"].notna() &
        ~df["dismissal_kind"].isin(not_bowler_wicket)
    ].groupby("bowler").size().reset_index(name="wickets")

    agg = agg.merge(wkts_df, on="bowler", how="left")
    agg["wickets"] = agg["wickets"].fillna(0)

    agg["overs_bowled"] = agg["balls_bowled"] / 6
    agg["economy"]      = np.where(
        agg["overs_bowled"] > 0,
        agg["runs_given"] / agg["overs_bowled"],
        0
    )
    agg["bowling_avg"]  = np.where(
        agg["wickets"] > 0,
        agg["runs_given"] / agg["wickets"],
        999
    )
    agg["dot_ball_pct"] = np.where(
        agg["balls_bowled"] > 0,
        agg["dot_balls"] / agg["balls_bowled"] * 100,
        0
    )
    agg["wickets_per_match"] = np.where(
        agg["matches"] > 0,
        agg["wickets"] / agg["matches"],
        0
    )
    return agg.set_index("bowler")


@st.cache_data(show_spinner=False)
def compute_pom_awards(matches: pd.DataFrame) -> pd.Series:
    """Count Player of Match awards per player."""
    return matches["player_of_match"].value_counts().rename("pom_awards")


@st.cache_data(show_spinner=False)
def get_all_players(deliveries: pd.DataFrame) -> list:
    batsmen = deliveries["batsman"].dropna().unique()
    bowlers = deliveries["bowler"].dropna().unique()
    return sorted(set(batsmen) | set(bowlers))


# ── Aura Score ────────────────────────────────────────────────────────────────
def compute_aura_score(bat: dict, bowl: dict, pom: int) -> dict:
    """
    Returns 6 radar dimensions (0–100) + a total Cosmic Aura Score.
    """

    # --- Batting Average (cap at 60) ---
    bat_avg_score = min(bat.get("batting_avg", 0), 60) / 60 * 100

    # --- Strike Rate (cap at 200) ---
    sr_score = min(bat.get("strike_rate", 0), 200) / 200 * 100

    # --- Boundary Power (cap at 40%) ---
    bpct_score = min(bat.get("boundary_pct", 0), 40) / 40 * 100

    # --- Bowling Economy Efficiency (lower is better; cap at 12 RPO)
    eco = bowl.get("economy", 12)
    eco_score = max(0, (12 - min(eco, 12)) / 12 * 100)

    # --- Wicket Threat (wickets per match, cap at 3) ---
    wpm = bowl.get("wickets_per_match", 0)
    wkt_score = min(wpm, 3) / 3 * 100

    # --- Match Impact (POM awards, cap at 15) ---
    impact_score = min(pom, 15) / 15 * 100

    total = (
        bat_avg_score * 0.22 +
        sr_score      * 0.20 +
        bpct_score    * 0.15 +
        eco_score     * 0.17 +
        wkt_score     * 0.16 +
        impact_score  * 0.10
    )

    return {
        "Batting Average": round(bat_avg_score, 1),
        "Strike Rate":     round(sr_score,      1),
        "Boundary Power":  round(bpct_score,    1),
        "Economy Rating":  round(eco_score,     1),
        "Wicket Threat":   round(wkt_score,     1),
        "Match Impact":    round(impact_score,  1),
        "total":           round(total,          1),
    }


# ── Plotly Radar Chart ────────────────────────────────────────────────────────
def make_radar(dims: list, scores1: dict, scores2: dict, name1: str, name2: str) -> go.Figure:
    cats = dims + [dims[0]]  # close the polygon

    v1 = [scores1[d] for d in dims] + [scores1[dims[0]]]
    v2 = [scores2[d] for d in dims] + [scores2[dims[0]]]

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=v1, theta=cats, fill="toself", name=name1,
        line=dict(color="#00e6c8", width=2.5),
        fillcolor="rgba(0,230,200,0.15)",
        marker=dict(size=5, color="#00e6c8"),
    ))
    fig.add_trace(go.Scatterpolar(
        r=v2, theta=cats, fill="toself", name=name2,
        line=dict(color="#ff2d78", width=2.5),
        fillcolor="rgba(255,45,120,0.15)",
        marker=dict(size=5, color="#ff2d78"),
    ))
    fig.update_layout(
        polar=dict(
            bgcolor="rgba(10,2,35,0.0)",
            angularaxis=dict(
                tickfont=dict(color="rgba(200,170,255,0.85)", size=11,
                              family="Rajdhani, sans-serif"),
                linecolor="rgba(160,60,255,0.3)",
                gridcolor="rgba(160,60,255,0.15)",
            ),
            radialaxis=dict(
                range=[0, 100],
                tickfont=dict(color="rgba(160,120,255,0.5)", size=8),
                gridcolor="rgba(160,60,255,0.15)",
                linecolor="rgba(160,60,255,0.25)",
            ),
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(
            font=dict(color="#d0b0ff", family="Rajdhani, sans-serif", size=13),
            bgcolor="rgba(10,2,35,0.6)",
            bordercolor="rgba(160,60,255,0.3)",
            borderwidth=1,
        ),
        margin=dict(l=60, r=60, t=30, b=30),
        height=400,
    )
    return fig


def make_bar_compare(stat_label: str, val1: float, val2: float,
                     name1: str, name2: str, fmt=".1f") -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=[name1], y=[val1],
        marker_color="#00e6c8",
        marker_line_color="rgba(0,230,200,0.5)",
        marker_line_width=1.5,
        text=[f"{val1:{fmt}}"], textposition="outside",
        textfont=dict(color="#00e6c8", family="Orbitron", size=12),
        name=name1,
    ))
    fig.add_trace(go.Bar(
        x=[name2], y=[val2],
        marker_color="#ff2d78",
        marker_line_color="rgba(255,45,120,0.5)",
        marker_line_width=1.5,
        text=[f"{val2:{fmt}}"], textposition="outside",
        textfont=dict(color="#ff2d78", family="Orbitron", size=12),
        name=name2,
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=False, tickfont=dict(color="#d0b0ff", family="Rajdhani", size=11)),
        yaxis=dict(showgrid=True, gridcolor="rgba(160,60,255,0.12)",
                   tickfont=dict(color="rgba(160,120,255,0.5)", size=9), zeroline=False),
        title=dict(text=stat_label, font=dict(color="rgba(160,120,255,0.7)",
                   family="Orbitron, monospace", size=10), x=0.5),
        legend=dict(font=dict(color="#d0b0ff", family="Rajdhani", size=11),
                    bgcolor="rgba(0,0,0,0)"),
        margin=dict(l=10, r=10, t=40, b=10),
        height=200,
        bargap=0.5,
        showlegend=False,
    )
    return fig


# ── CSS for Chaos Charts ──────────────────────────────────────────────────────
CHAOS_CSS = """
<style>
.aura-title {
    font-family: 'Orbitron', monospace;
    font-size: 0.72rem;
    letter-spacing: 4px;
    text-transform: uppercase;
    color: #ff2d78;
    text-shadow: 0 0 8px rgba(255,45,120,0.7);
    margin-bottom: 0.75rem;
    padding-left: 0.6rem;
    border-left: 3px solid #ff2d78;
}
.player-card {
    background: rgba(10,2,35,0.85);
    border-radius: 16px;
    padding: 1.25rem 1.5rem;
    position: relative;
    overflow: hidden;
    text-align: center;
}
.player-card.teal-card  { border: 1px solid rgba(0,230,200,0.4); }
.player-card.pink-card  { border: 1px solid rgba(255,45,120,0.4); }
.player-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
}
.player-card.teal-card::before { background: linear-gradient(90deg,transparent,#00e6c8,transparent); }
.player-card.pink-card::before { background: linear-gradient(90deg,transparent,#ff2d78,transparent); }
.player-avatar { font-size: 2.5rem; margin-bottom: 0.35rem; }
.player-name-display {
    font-family: 'Orbitron', monospace;
    font-size: 0.9rem;
    font-weight: 700;
    letter-spacing: 2px;
    margin-bottom: 0.25rem;
}
.teal-name  { color: #00e6c8; text-shadow: 0 0 10px rgba(0,230,200,0.6); }
.pink-name  { color: #ff2d78; text-shadow: 0 0 10px rgba(255,45,120,0.6); }
.aura-score-ring {
    display: inline-block;
    border-radius: 50%;
    width: 90px; height: 90px;
    line-height: 90px;
    font-family: 'Orbitron', monospace;
    font-size: 1.4rem;
    font-weight: 900;
    margin: 0.6rem auto;
}
.teal-ring {
    background: radial-gradient(circle, rgba(0,230,200,0.15), transparent);
    border: 2px solid #00e6c8;
    color: #00e6c8;
    box-shadow: 0 0 20px rgba(0,230,200,0.4);
}
.pink-ring {
    background: radial-gradient(circle, rgba(255,45,120,0.15), transparent);
    border: 2px solid #ff2d78;
    color: #ff2d78;
    box-shadow: 0 0 20px rgba(255,45,120,0.4);
}
.aura-label {
    font-family: 'Rajdhani', sans-serif;
    font-size: 0.7rem;
    letter-spacing: 3px;
    text-transform: uppercase;
    color: rgba(180,150,255,0.6);
}
.stat-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.45rem 0;
    border-bottom: 1px solid rgba(160,60,255,0.1);
    font-family: 'Rajdhani', sans-serif;
}
.stat-key {
    font-size: 0.8rem;
    letter-spacing: 1px;
    color: rgba(180,150,255,0.65);
    text-transform: uppercase;
}
.stat-val {
    font-size: 1rem;
    font-weight: 700;
    letter-spacing: 1px;
}
.winner-banner {
    text-align: center;
    padding: 1.5rem;
    border-radius: 16px;
    background: rgba(160,32,240,0.12);
    border: 1px solid rgba(160,32,240,0.35);
    margin: 1rem 0;
    position: relative;
    overflow: hidden;
}
.winner-banner::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, #a020f0, #ff2d78, #00e6c8, transparent);
}
.winner-text {
    font-family: 'Orbitron', monospace;
    font-size: 0.75rem;
    letter-spacing: 4px;
    color: rgba(200,170,255,0.7);
    text-transform: uppercase;
    margin-bottom: 0.5rem;
}
.winner-name {
    font-family: 'Orbitron', monospace;
    font-size: 1.5rem;
    font-weight: 900;
    letter-spacing: 3px;
    text-shadow: 0 0 20px rgba(160,32,240,0.8), 0 0 40px rgba(160,32,240,0.4);
    color: #fff;
}
.tie-text {
    font-family: 'Orbitron', monospace;
    font-size: 1.1rem;
    font-weight: 700;
    color: #a020f0;
    text-shadow: 0 0 15px rgba(160,32,240,0.7);
    letter-spacing: 3px;
}
.search-hint {
    font-family: 'Rajdhani', sans-serif;
    font-size: 0.78rem;
    color: rgba(140,110,200,0.55);
    letter-spacing: 1px;
    text-align: center;
    margin-top: -0.5rem;
    margin-bottom: 0.5rem;
}
.chaos-header {
    text-align: center;
    margin-bottom: 2rem;
}
.chaos-title-big {
    font-family: 'Orbitron', monospace;
    font-size: 1.6rem;
    font-weight: 900;
    letter-spacing: 5px;
    color: #fff;
    text-shadow: 0 0 15px #a020f0, 0 0 30px rgba(160,32,240,0.5);
    margin-bottom: 0.4rem;
}
.chaos-subtitle {
    font-family: 'Rajdhani', sans-serif;
    font-size: 0.85rem;
    letter-spacing: 3px;
    color: rgba(180,150,255,0.6);
    text-transform: uppercase;
}
.section-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(160,32,240,0.4), transparent);
    margin: 1.5rem 0;
}
</style>
"""


# ── Main render function called from app.py ───────────────────────────────────
def render(deliveries, matches):
    st.markdown(CHAOS_CSS, unsafe_allow_html=True)

    st.markdown("""
    <div class="chaos-header">
        <div class="chaos-title-big">🌌 CHAOS CHARTS</div>
        <div class="chaos-subtitle">Cosmic Player Aura · Battle of Legends</div>
    </div>
    """, unsafe_allow_html=True)

    # ── Pre-compute stats (cached) ──
    bat_stats  = compute_batting_stats(deliveries)
    bowl_stats = compute_bowling_stats(deliveries)
    pom_awards = compute_pom_awards(matches)
    all_players = get_all_players(deliveries)

    # ── Player selection ──
    st.markdown('<div class="aura-title">⚡ Select Two Players to Compare</div>',
                unsafe_allow_html=True)
    st.markdown('<div class="cosmic-card">', unsafe_allow_html=True)

    col_a, col_vs, col_b = st.columns([5, 1, 5])
    with col_a:
        p1 = st.selectbox("Player 1", all_players, key="cc_p1",
                          index=all_players.index("V Kohli") if "V Kohli" in all_players else 0)
    with col_vs:
        st.markdown("""
        <div style="text-align:center;padding-top:1.8rem;font-family:'Orbitron',monospace;
                    font-size:0.8rem;letter-spacing:2px;color:rgba(160,32,240,0.7);">VS</div>
        """, unsafe_allow_html=True)
    with col_b:
        default_p2 = "RG Sharma" if "RG Sharma" in all_players else all_players[1]
        p2 = st.selectbox("Player 2", all_players, key="cc_p2",
                          index=all_players.index(default_p2))
    st.markdown('</div>', unsafe_allow_html=True)

    if p1 == p2:
        st.warning("⚠ Please select two different players.")
        return

    run_btn = st.button("🔮 ANALYSE AURA", key="aura_btn")
    if not run_btn:
        st.markdown("""
        <div class="search-hint">
            Select two IPL players above and hit ANALYSE AURA to reveal their cosmic battle stats.
        </div>""", unsafe_allow_html=True)
        return

    # ── Gather stats ──
    def safe_bat(name):
        if name in bat_stats.index:
            return bat_stats.loc[name].to_dict()
        return {"total_runs": 0, "balls_faced": 0, "fours": 0, "sixes": 0,
                "innings": 0, "dismissals": 0, "batting_avg": 0,
                "strike_rate": 0, "boundary_pct": 0, "highest_score": 0}

    def safe_bowl(name):
        if name in bowl_stats.index:
            return bowl_stats.loc[name].to_dict()
        return {"balls_bowled": 0, "runs_given": 0, "wickets": 0, "economy": 0,
                "bowling_avg": 999, "dot_ball_pct": 0, "wickets_per_match": 0,
                "matches": 0, "overs_bowled": 0, "dot_balls": 0}

    b1, b2 = safe_bat(p1), safe_bat(p2)
    w1, w2 = safe_bowl(p1), safe_bowl(p2)
    pom1   = int(pom_awards.get(p1, 0))
    pom2   = int(pom_awards.get(p2, 0))

    aura1 = compute_aura_score(b1, w1, pom1)
    aura2 = compute_aura_score(b2, w2, pom2)

    # ── Player cards + aura scores ──
    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
    card1, spacer, card2 = st.columns([5, 1, 5])

    with card1:
        st.markdown(f"""
        <div class="player-card teal-card">
            <div class="player-avatar">🏏</div>
            <div class="player-name-display teal-name">{p1}</div>
            <div class="aura-label">Player 1</div>
            <div class="aura-score-ring teal-ring">{aura1["total"]}</div>
            <div class="aura-label" style="margin-top:0.3rem;">COSMIC AURA</div>
        </div>
        """, unsafe_allow_html=True)

    with card2:
        st.markdown(f"""
        <div class="player-card pink-card">
            <div class="player-avatar">🎯</div>
            <div class="player-name-display pink-name">{p2}</div>
            <div class="aura-label">Player 2</div>
            <div class="aura-score-ring pink-ring">{aura2["total"]}</div>
            <div class="aura-label" style="margin-top:0.3rem;">COSMIC AURA</div>
        </div>
        """, unsafe_allow_html=True)

    # ── Winner Banner ──
    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
    diff = abs(aura1["total"] - aura2["total"])
    if diff < 2:
        st.markdown("""
        <div class="winner-banner">
            <div class="winner-text">⚡ Cosmic Verdict</div>
            <div class="tie-text">⚖ EQUAL AURA — LEGENDARY TIE ⚖</div>
        </div>""", unsafe_allow_html=True)
    else:
        winner = p1 if aura1["total"] > aura2["total"] else p2
        winner_color = "#00e6c8" if aura1["total"] > aura2["total"] else "#ff2d78"
        margin = round(diff, 1)
        st.markdown(f"""
        <div class="winner-banner">
            <div class="winner-text">⚡ Cosmic Verdict — Higher Aura</div>
            <div class="winner-name" style="color:{winner_color};
                 text-shadow:0 0 20px {winner_color},0 0 40px {winner_color};">
                ✦ {winner} ✦
            </div>
            <div class="aura-label" style="margin-top:0.5rem;">
                Leads by {margin} aura points
            </div>
        </div>""", unsafe_allow_html=True)

    # ── Radar Chart ──
    st.markdown('<div class="aura-title" style="margin-top:1.5rem;">🕸 Aura Radar — 6-Dimension Showdown</div>',
                unsafe_allow_html=True)
    dims = ["Batting Average", "Strike Rate", "Boundary Power",
            "Economy Rating", "Wicket Threat", "Match Impact"]
    radar = make_radar(dims, aura1, aura2, p1, p2)
    st.plotly_chart(radar, use_container_width=True, config={"displayModeBar": False})

    # ── Stat Tables ──
    st.markdown('<div class="aura-title">📊 Head-to-Head Stats Breakdown</div>',
                unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["🏏 Batting", "🎳 Bowling", "🏆 Match Impact"])

    with tab1:
        bat_rows = [
            ("Total Runs",      int(b1["total_runs"]),     int(b2["total_runs"]),     ""),
            ("Batting Average", round(b1["batting_avg"],2), round(b2["batting_avg"],2), ".2f"),
            ("Strike Rate",     round(b1["strike_rate"],1), round(b2["strike_rate"],1), ".1f"),
            ("Balls Faced",     int(b1["balls_faced"]),    int(b2["balls_faced"]),    ""),
            ("Fours (4s)",      int(b1["fours"]),          int(b2["fours"]),          ""),
            ("Sixes (6s)",      int(b1["sixes"]),          int(b2["sixes"]),          ""),
            ("Boundary %",      round(b1["boundary_pct"],1),round(b2["boundary_pct"],1),".1f%"),
            ("Highest Score",   int(b1["highest_score"]),  int(b2["highest_score"]),  ""),
            ("Dismissals",      int(b1["dismissals"]),     int(b2["dismissals"]),     ""),
        ]
        _render_stat_table(bat_rows, p1, p2)

        # Mini bar charts
        bc1, bc2, bc3 = st.columns(3)
        with bc1:
            st.plotly_chart(
                make_bar_compare("TOTAL RUNS", int(b1["total_runs"]), int(b2["total_runs"]), p1, p2, "d"),
                use_container_width=True, config={"displayModeBar": False})
        with bc2:
            st.plotly_chart(
                make_bar_compare("BATTING AVG", round(b1["batting_avg"],2),
                                 round(b2["batting_avg"],2), p1, p2, ".2f"),
                use_container_width=True, config={"displayModeBar": False})
        with bc3:
            st.plotly_chart(
                make_bar_compare("STRIKE RATE", round(b1["strike_rate"],1),
                                 round(b2["strike_rate"],1), p1, p2, ".1f"),
                use_container_width=True, config={"displayModeBar": False})

    with tab2:
        bowl_rows = [
            ("Wickets",          int(w1["wickets"]),              int(w2["wickets"]),              ""),
            ("Economy Rate",     round(w1["economy"],2),          round(w2["economy"],2),          ".2f"),
            ("Bowling Average",  round(w1["bowling_avg"] if w1["bowling_avg"]<999 else 0, 2),
                                 round(w2["bowling_avg"] if w2["bowling_avg"]<999 else 0, 2),      ".2f"),
            ("Overs Bowled",     round(w1["overs_bowled"],1),     round(w2["overs_bowled"],1),     ".1f"),
            ("Runs Conceded",    int(w1["runs_given"]),           int(w2["runs_given"]),           ""),
            ("Dot Balls",        int(w1["dot_balls"]),            int(w2["dot_balls"]),            ""),
            ("Dot Ball %",       round(w1["dot_ball_pct"],1),     round(w2["dot_ball_pct"],1),     ".1f%"),
            ("Wickets/Match",    round(w1["wickets_per_match"],2),round(w2["wickets_per_match"],2),".2f"),
        ]
        _render_stat_table(bowl_rows, p1, p2)

        bc4, bc5, bc6 = st.columns(3)
        with bc4:
            st.plotly_chart(
                make_bar_compare("WICKETS", int(w1["wickets"]), int(w2["wickets"]), p1, p2, "d"),
                use_container_width=True, config={"displayModeBar": False})
        with bc5:
            eco1 = round(w1["economy"], 2)
            eco2 = round(w2["economy"], 2)
            st.plotly_chart(
                make_bar_compare("ECONOMY (lower=better)", eco1, eco2, p1, p2, ".2f"),
                use_container_width=True, config={"displayModeBar": False})
        with bc6:
            st.plotly_chart(
                make_bar_compare("DOT BALL %", round(w1["dot_ball_pct"],1),
                                 round(w2["dot_ball_pct"],1), p1, p2, ".1f"),
                use_container_width=True, config={"displayModeBar": False})

    with tab3:
        impact_rows = [
            ("Player of Match Awards", pom1,  pom2,  ""),
            ("Matches as Batsman",     int(b1["innings"]),  int(b2["innings"]),  ""),
            ("Matches as Bowler",      int(w1["matches"]),  int(w2["matches"]),  ""),
        ]
        _render_stat_table(impact_rows, p1, p2)
        st.plotly_chart(
            make_bar_compare("PLAYER OF MATCH AWARDS", pom1, pom2, p1, p2, "d"),
            use_container_width=True, config={"displayModeBar": False})

    # ── Aura Dimension bars ──
    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="aura-title">🌠 Aura Dimension Scores (0–100)</div>',
                unsafe_allow_html=True)
    _render_aura_bars(dims, aura1, aura2, p1, p2)


def _render_stat_table(rows, p1, p2):
    header = (
        f"<div class='stat-row'>"
        f"<div class='stat-key' style='width:40%'>Stat</div>"
        f"<div class='stat-val teal-name' style='width:28%;text-align:center'>{p1[:12]}</div>"
        f"<div class='stat-val pink-name'  style='width:28%;text-align:center'>{p2[:12]}</div>"
        f"</div>"
    )
    st.markdown(f"<div class='cosmic-card'>{header}", unsafe_allow_html=True)
    for label, v1, v2, fmt in rows:
        better_1 = v1 > v2 if "economy" not in label.lower() else v1 < v2
        c1 = "#00e6c8" if better_1 else "rgba(200,170,255,0.65)"
        c2 = "#ff2d78" if not better_1 else "rgba(200,170,255,0.65)"
        if v1 == v2:
            c1 = c2 = "rgba(200,170,255,0.65)"
        def fmtval(v, f):
            if not f:
                return str(v)
            if f.endswith("%"):
                return f"{v:{f[:-1]}}%"
            return f"{v:{f}}"
        fv1 = fmtval(v1, fmt)
        fv2 = fmtval(v2, fmt)
        st.markdown(
            f"<div class='stat-row'>"
            f"<div class='stat-key' style='width:40%'>{label}</div>"
            f"<div class='stat-val' style='color:{c1};width:28%;text-align:center'>{fv1}</div>"
            f"<div class='stat-val' style='color:{c2};width:28%;text-align:center'>{fv2}</div>"
            f"</div>",
            unsafe_allow_html=True
        )
    st.markdown("</div>", unsafe_allow_html=True)


def _render_aura_bars(dims, aura1, aura2, p1, p2):
    st.markdown("<div class='cosmic-card'>", unsafe_allow_html=True)
    for dim in dims:
        v1 = aura1[dim]
        v2 = aura2[dim]
        st.markdown(f"""
        <div style="margin-bottom:1rem;">
            <div style="font-family:'Rajdhani',sans-serif;font-size:0.8rem;letter-spacing:2px;
                        text-transform:uppercase;color:rgba(180,150,255,0.65);margin-bottom:0.35rem;">
                {dim}
            </div>
            <div style="display:flex;align-items:center;gap:0.6rem;">
                <div style="font-family:'Orbitron',monospace;font-size:0.75rem;color:#00e6c8;
                            width:36px;text-align:right;">{v1}</div>
                <div style="flex:1;position:relative;height:8px;background:rgba(255,255,255,0.05);
                            border-radius:4px;overflow:visible;">
                    <div style="position:absolute;top:0;left:0;width:{v1}%;height:100%;
                                background:linear-gradient(90deg,#00e6c8,rgba(0,230,200,0.4));
                                border-radius:4px;"></div>
                </div>
                <div style="font-family:'Orbitron',monospace;font-size:0.65rem;letter-spacing:1px;
                            color:rgba(160,32,240,0.5);width:28px;text-align:center;">◈</div>
                <div style="flex:1;position:relative;height:8px;background:rgba(255,255,255,0.05);
                            border-radius:4px;overflow:visible;">
                    <div style="position:absolute;top:0;right:0;width:{v2}%;height:100%;
                                background:linear-gradient(270deg,#ff2d78,rgba(255,45,120,0.4));
                                border-radius:4px;"></div>
                </div>
                <div style="font-family:'Orbitron',monospace;font-size:0.75rem;color:#ff2d78;
                            width:36px;">{v2}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)
