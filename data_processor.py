"""
data_processor.py
Run this ONCE locally to generate netflix_clean.csv and model.pkl
Usage: python data_processor.py
"""

import pandas as pd
import numpy as np
import ast
import warnings
import joblib
from sklearn.preprocessing import MinMaxScaler, LabelEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error

warnings.filterwarnings("ignore")

# ── 1. LOAD ──────────────────────────────────────────────────────────────────
print("Loading data...")
df = pd.read_csv("titles.csv")
print(f"  Raw shape: {df.shape}")

# ── 2. CLEAN ─────────────────────────────────────────────────────────────────
df = df.drop_duplicates(subset="id")
df = df[df["title"].notna()].copy()

df["imdb_score"]      = df["imdb_score"].fillna(df["imdb_score"].median())
df["tmdb_score"]      = df["tmdb_score"].fillna(df["tmdb_score"].median())
df["imdb_votes"]      = df["imdb_votes"].fillna(df["imdb_votes"].median())
df["tmdb_popularity"] = df["tmdb_popularity"].fillna(df["tmdb_popularity"].median())
df["age_certification"] = df["age_certification"].fillna("Not Rated")
df["seasons"]         = df["seasons"].fillna(1)

med_runtime = df[df["runtime"] > 0]["runtime"].median()
df["runtime"] = df["runtime"].replace(0, med_runtime).astype(int)

# ── 3. PARSE LIST COLUMNS ────────────────────────────────────────────────────
def first_item(x):
    try:
        items = ast.literal_eval(x)
        return items[0] if items else "Unknown"
    except:
        return "Unknown"

def all_items(x):
    try:
        return ", ".join(ast.literal_eval(x))
    except:
        return "Unknown"

df["primary_genre"]   = df["genres"].apply(first_item)
df["genres_str"]      = df["genres"].apply(all_items)
df["primary_country"] = df["production_countries"].apply(first_item)
df["countries_str"]   = df["production_countries"].apply(all_items)
df["decade"]          = (df["release_year"] // 10 * 10).astype(str) + "s"

# ── 4. FEATURE ENGINEERING: success_score (0–100) ────────────────────────────
feats = df[["imdb_score", "tmdb_score", "tmdb_popularity", "imdb_votes"]].copy()
feats["imdb_votes_log"] = np.log1p(feats["imdb_votes"])

scaler = MinMaxScaler()
norm = scaler.fit_transform(feats[["imdb_score", "tmdb_score", "tmdb_popularity", "imdb_votes_log"]])

# Weights: IMDb 40% | TMDB score 25% | Popularity 20% | Votes 15%
df["success_score"] = (norm[:, 0]*40 + norm[:, 1]*25 + norm[:, 2]*20 + norm[:, 3]*15).round(2)

# ── 5. FINAL COLUMNS ─────────────────────────────────────────────────────────
keep_cols = [
    "id", "title", "type", "release_year", "age_certification",
    "runtime", "seasons", "imdb_score", "imdb_votes",
    "tmdb_popularity", "tmdb_score", "primary_genre", "genres_str",
    "primary_country", "countries_str", "success_score", "decade"
]
df = df[keep_cols]
print(f"  Clean shape: {df.shape}")
df.to_csv("netflix_clean.csv", index=False)
print("  ✓ netflix_clean.csv saved")

# ── 6. TRAIN ML MODEL ────────────────────────────────────────────────────────
print("Training model...")
ml_df = df[["primary_genre", "runtime", "release_year", "primary_country", "type", "success_score"]].dropna()

le_genre   = LabelEncoder()
le_country = LabelEncoder()
le_type    = LabelEncoder()

ml_df = ml_df.copy()
ml_df["genre_enc"]   = le_genre.fit_transform(ml_df["primary_genre"])
ml_df["country_enc"] = le_country.fit_transform(ml_df["primary_country"])
ml_df["type_enc"]    = le_type.fit_transform(ml_df["type"])

X = ml_df[["genre_enc", "runtime", "release_year", "country_enc", "type_enc"]]
y = ml_df["success_score"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
print(f"  R² Score : {r2_score(y_test, y_pred):.3f}")
print(f"  MAE      : {mean_absolute_error(y_test, y_pred):.3f}")

joblib.dump({
    "model":     model,
    "le_genre":  le_genre,
    "le_country":le_country,
    "le_type":   le_type,
    "genres":    sorted(ml_df["primary_genre"].unique().tolist()),
    "countries": sorted(ml_df["primary_country"].unique().tolist()),
    "types":     sorted(ml_df["type"].unique().tolist()),
}, "model.pkl")
print("  ✓ model.pkl saved")
print("\nDone! Upload netflix_clean.csv and model.pkl to GitHub.")