# 🔮 CRICASTRO — Cricket · Cosmos · Intelligence

<div align="center">

![CRICASTRO](https://img.shields.io/badge/CRICASTRO-AI%20Cricket%20Intelligence-a020f0?style=for-the-badge&labelColor=020010)
![Python](https://img.shields.io/badge/Python-3.9-00e6c8?style=for-the-badge&logo=python&logoColor=white&labelColor=020010)
![Streamlit](https://img.shields.io/badge/Streamlit-1.27-ff2d78?style=for-the-badge&logo=streamlit&logoColor=white&labelColor=020010)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.3-a020f0?style=for-the-badge&logo=scikitlearn&logoColor=white&labelColor=020010)

**An AI-powered IPL analytics platform with a dark cosmic theme.**  
Predict match outcomes in real time and compare player cosmic auras head-to-head.

</div>

---

## ✨ Features

### 🔐 CRICASTRO Login Portal
- Branded full-screen login page with animated glowing logo
- Session-based authentication (no page reloads)
- Cosmic dark theme with neon purple, teal, and electric pink accents
- Animated floating card with sliding rainbow border

### 🏏 IPL Win Predictor
- Live match win-probability prediction using a trained Logistic Regression model
- Input current match state: batting team, bowling team, city, target, score, wickets, overs
- Real-time probability output for both teams with an animated dual progress bar
- Covers all 8 IPL franchises and 29 match venues

### 🌌 Chaos Charts — Player Aura Engine
- **559 real IPL players** drawn from 179,078 ball-by-ball records
- Select any two players by name and compare their full statistical profiles
- **Cosmic Aura Score** (0–100) across 6 weighted dimensions
- **6-axis Radar Chart** — teal vs pink spider chart showdown
- **Cosmic Verdict** banner naming the higher-aura player
- Three stat tabs: Batting, Bowling, Match Impact
- Mini bar charts and mirrored dual progress bars per dimension

---

## 🧠 How the Aura Score Works

The Cosmic Aura Score is a weighted composite of 6 dimensions, each normalized to 0–100:

| Dimension | Weight | Source Metric |
|---|---|---|
| Batting Average | 22% | Runs ÷ Dismissals (capped at 60) |
| Strike Rate | 20% | Runs per 100 balls (capped at 200) |
| Boundary Power | 15% | (4s + 6s) ÷ Balls faced × 100 |
| Economy Rating | 17% | Runs conceded per over (inverted — lower is better) |
| Wicket Threat | 16% | Wickets per match (capped at 3) |
| Match Impact | 10% | Player of Match awards (capped at 15) |

---

## 🚀 Getting Started

### Prerequisites

- Python 3.9+
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/your-username/cricastro.git
cd cricastro

# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py --server.port 5000
```

### Demo Credentials

| Username | Password |
|----------|----------|
| `demo`   | `ipl2024`  |
| `admin`  | `cricastro` |
| `guest`  | `guest123` |

---

## 📁 Project Structure

```
cricastro/
├── app.py              # Main Streamlit app — login, routing, Win Predictor
├── chaos_charts.py     # Chaos Charts engine — stats, aura, radar charts
├── pipe.pkl            # Trained Logistic Regression pipeline
├── deliveries.csv      # Ball-by-ball IPL data (179,078 rows)
├── matches.csv         # Match-level IPL data
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

---

## 🛠 Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit + Custom CSS (Orbitron & Rajdhani fonts) |
| ML Model | Scikit-learn — Logistic Regression Pipeline |
| Data Processing | Pandas, NumPy |
| Charts | Plotly (radar, bar charts) |
| State Management | Streamlit Session State |
| Styling | CSS animations, glassmorphism, neon glows |

---

## 📊 Dataset

The app uses historical IPL ball-by-ball data:

- **deliveries.csv** — Every ball bowled: batsman, bowler, runs, dismissals, extras
- **matches.csv** — Match metadata: teams, venue, winner, Player of Match

Stats computed on the fly (cached for performance):
- Batting: total runs, average, strike rate, boundary %, highest score
- Bowling: wickets, economy, bowling average, dot ball %
- Impact: Player of Match awards, appearances

---

## 🎨 Design System

| Token | Value | Usage |
|---|---|---|
| Background | `#020010` | Base dark space |
| Neon Purple | `#a020f0` | Primary accent, borders, glows |
| Electric Teal | `#00e6c8` | Player 1, batting team, success |
| Electric Pink | `#ff2d78` | Player 2, bowling team, alerts |
| Font (display) | Orbitron | Headings, scores, badges |
| Font (body) | Rajdhani | Labels, stats, descriptions |

---

## 🔑 Win Predictor — How It Works

The model was trained on IPL match data using a `Pipeline` with:
- Feature engineering: runs left, balls left, wickets remaining, CRR, RRR
- Classifier: Logistic Regression
- Output: win probability for both batting and bowling teams

**Input fields:**

| Field | Description |
|---|---|
| Batting Team | Team currently batting in the second innings |
| Bowling Team | Team currently bowling |
| City | Match venue city |
| Target | First innings total to chase |
| Current Score | Runs scored by batting team so far |
| Wickets Lost | Wickets fallen (0–9) |
| Overs Completed | Overs bowled so far (1–20) |

---

## 🌟 Sample Aura Comparison

**V Kohli vs RG Sharma** (from IPL dataset):

| Stat | V Kohli | RG Sharma |
|---|---|---|
| Total Runs | 5,429 | 4,914 |
| Batting Avg | 37.97 | 31.70 |
| Strike Rate | 132.0 | 131.2 |
| Sixes | 191 | 194 |
| Player of Match | 12 | 17 |
| **Cosmic Aura** | **46.8** | **49.2** |

*Rohit Sharma leads by 2.4 aura points — the cosmic verdict!*

---

## 📦 Dependencies

```
streamlit==1.27.2
scikit-learn==1.3.2
pandas
numpy
plotly
matplotlib
requests==2.31.0
```

---

<div align="center">

Made with 🔮 by CRICASTRO · Cricket meets the Cosmos

</div>
"# cricastro" 
"# cricastro" 
