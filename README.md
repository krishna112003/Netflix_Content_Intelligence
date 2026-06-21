# 🎬 Netflix Content Intelligence Platform

> End-to-end data analytics portfolio project · SQL · Python · Streamlit · Tableau Public

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://your-app.streamlit.app)

---

## 📁 Project Structure

```
Netflix_Content_Intelligence/
│
├── app.py                  # Streamlit multi-page app (5 pages)
├── data_processor.py       # Data cleaning + ML training script (run locally once)
├── netflix_clean.csv       # Cleaned dataset (committed to repo)
├── model.pkl               # Trained Random Forest model (committed to repo)
├── sql_analysis.sql        # 30 interview-level SQL queries
├── requirements.txt        # Python dependencies
└── README.md               # This file
```

---

## 🏗️ Architecture

```
titles.csv (raw)
      │
      ▼
data_processor.py     ← run locally
      │
      ├──► netflix_clean.csv   ─┐
      └──► model.pkl           ─┤
                                ▼
                           app.py (Streamlit)
                                │
                  ┌─────────────┼──────────────┐
                  ▼             ▼              ▼
              Home        Analytics       Content
                          Dashboard       Explorer
                                │
                     ┌──────────┴──────────┐
                     ▼                     ▼
              AI Predictor          Tableau Dashboard
```

---

## 🚀 Quick Start (Local)

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/Netflix_Content_Intelligence.git
cd Netflix_Content_Intelligence

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Optional) Re-generate cleaned data + model from raw CSV
#    Place titles.csv in the project root first
python data_processor.py

# 4. Run the app
streamlit run app.py
```

---

## ☁️ Deploy to Streamlit Cloud

1. Push this entire folder to a **public GitHub repo**
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Click **New app**
4. Select your repo, branch (`main`), and set **Main file path** to `app.py`
5. Click **Deploy** — that's it ✅

> **No secrets, no environment variables, no database needed.**

---

## 📊 Streamlit Pages

| Page | Description |
|------|-------------|
| 🏠 Home | KPI cards, content trends, key insights |
| 📊 Analytics Dashboard | Genre bars, country charts, heatmaps, scatter, correlations |
| 🔍 Content Explorer | Search + filter all 5,800+ titles with live stats |
| 🤖 AI Success Predictor | Random Forest prediction with gauge chart |
| 📈 Tableau Dashboard | Embedded Tableau Public (5 interactive dashboards) |

---

## 🗄️ SQL Analysis (30 Queries)

File: `sql_analysis.sql`

| Category | Queries |
|----------|---------|
| Basic Aggregations | Q1–Q8 |
| Subqueries | Q9–Q12 |
| CTEs | Q13–Q16 |
| Window Functions | Q17–Q25 (ROW_NUMBER, RANK, DENSE_RANK, LAG, LEAD, NTILE) |
| Joins & Advanced | Q26–Q30 |

---

## 🤖 Machine Learning Model

- **Algorithm**: Random Forest Regressor (100 trees)
- **Target**: `success_score` (0–100, weighted composite)
- **Features**: Genre, Runtime, Release Year, Country, Content Type
- **Formula**: `success_score = IMDb×40% + TMDB×25% + Popularity×20% + Votes×15%` (MinMax normalized)

---

## 📈 Tableau Setup

1. Connect Tableau Desktop to `netflix_clean.csv`
2. Create 10 worksheets (see guide in the Tableau Dashboard page of the app)
3. Build 5 dashboards: Executive Overview, Genre Intelligence, Country Analytics, Success Drivers, Content Explorer
4. Publish to Tableau Public
5. Copy embed URL → paste into `TABLEAU_EMBED_URL` in `app.py`

---

## 🛠️ Tech Stack

| Layer | Tool |
|-------|------|
| Data Cleaning | Python · Pandas · NumPy |
| Machine Learning | Scikit-learn (Random Forest) |
| Visualisation | Plotly |
| Frontend | Streamlit + Custom CSS (dark/glassmorphism) |
| BI Dashboard | Tableau Public |
| SQL | SQLite / any RDBMS |
| Deployment | Streamlit Community Cloud · GitHub |

---

## 📌 Interview Talking Points

- **Feature Engineering**: Created `success_score` as a normalized weighted composite of IMDb, TMDB, popularity, and votes
- **SQL**: Wrote 30 queries using CTEs, window functions (ROW_NUMBER, RANK, DENSE_RANK, LAG, LEAD, NTILE), subqueries, and joins
- **ML**: Trained Random Forest; discussed R² and MAE; built a prediction interface
- **Architecture**: Kept app stateless — CSV + pkl files only, no database needed in production
- **Deployment**: Zero-config deploy on Streamlit Cloud from GitHub
