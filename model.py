"""Fit the final gradient boosting pipeline from notebooks/Modeling.ipynb."""
from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OrdinalEncoder

from features import TEXT_COLS, add_text_features

ROOT = Path(__file__).parent
SOUND = ["duration_ms", "explicit", "danceability", "energy", "loudness",
         "speechiness", "acousticness", "instrumentalness", "liveness", "valence", "tempo"]
FEATURES = SOUND + ["track_genre"] + TEXT_COLS


def train():
    data = pd.read_csv(ROOT / "data/processed/spotify_features.csv")
    X = data[FEATURES].astype({"explicit": int})
    y = data.popularity
    split = GroupShuffleSplit(n_splits=1, test_size=.2, random_state=42)
    train_idx, test_idx = next(split.split(X, y, data.song_group))
    prep = ColumnTransformer([
        ("genre", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1), ["track_genre"]),
        ("num", "passthrough", SOUND + TEXT_COLS),
    ])
    model = make_pipeline(prep, HistGradientBoostingRegressor(
        max_iter=500, learning_rate=.05, max_leaf_nodes=63, categorical_features=[0],
        random_state=42, early_stopping=False))
    model.fit(X.iloc[train_idx], y.iloc[train_idx])
    print("Test R²:", model.score(X.iloc[test_idx], y.iloc[test_idx]), flush=True)
    return model, sorted(data.track_genre.unique())


def estimate(model, genres, fields):
    row = {}
    for key in ["track_name", "album_name", "track_genre"]:
        row[key] = fields[key].strip()
        if not row[key] or len(row[key]) > 500:
            raise ValueError
    if row["track_genre"] not in genres:
        raise ValueError
    for key in SOUND:
        value = float(fields[key])
        bounds = {"duration_ms": (1, 86400000), "tempo": (0, 500), "loudness": (-100, 20)}
        low, high = bounds.get(key, (0, 1))
        if not low <= value <= high:
            raise ValueError
        row[key] = value
    X = add_text_features(pd.DataFrame([row]))[FEATURES]
    return round(float(model.predict(X)[0]))
