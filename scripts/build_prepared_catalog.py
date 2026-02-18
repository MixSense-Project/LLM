#!/usr/bin/env python3
"""Build MixSense local assets from raw CSV exports.

Expected inputs (NOT committed to git):
  data/meta_data_ppc.csv
  data/test_ind.csv

Outputs:
  mixsense_outputs/prepared_catalog.pkl
  mixsense_outputs/prepared_catalog.csv
  mixsense_outputs/taxonomy_allowed_values.json

Run:
  python scripts/build_prepared_catalog.py
"""

from __future__ import annotations

import json
import re
import ast
from pathlib import Path
from collections import Counter

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "mixsense_outputs"
OUT_DIR.mkdir(exist_ok=True)

META_PATH = DATA_DIR / "meta_data_ppc.csv"
TEST_PATH = DATA_DIR / "test_ind.csv"

SPLIT_RE = re.compile(r"[,\|/;]+")

REQUIRED_COLS = [
    "track_id", "title", "artist", "artist_id",
    "popularity", "release_date",
    "genre", "sub_genre",
    "mood_tags", "context_tags",
    "youtube_video_id",
]

def parse_tags_cell(x):
    if x is None or (isinstance(x, float) and pd.isna(x)):
        return []
    if isinstance(x, (list, tuple, set)):
        return [str(t).strip() for t in x if str(t).strip()]
    s = str(x).strip()
    if not s or s.lower() in {"nan","none","null"}:
        return []
    if (s.startswith("[") and s.endswith("]")) or (s.startswith("(") and s.endswith(")")):
        try:
            v = ast.literal_eval(s)
            if isinstance(v, (list, tuple, set)):
                return [str(t).strip() for t in v if str(t).strip()]
        except Exception:
            pass
    return [p.strip() for p in SPLIT_RE.split(s) if p.strip()]

def load_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Missing input: {path} (Put raw csv into ./data/)")
    return pd.read_csv(path)

def ensure_columns(df: pd.DataFrame) -> pd.DataFrame:
    for c in REQUIRED_COLS:
        if c not in df.columns:
            df[c] = None
    return df[REQUIRED_COLS].copy()

def build_prepared_catalog(meta: pd.DataFrame, test: pd.DataFrame) -> pd.DataFrame:
    df = pd.concat([ensure_columns(meta), ensure_columns(test)], ignore_index=True)
    # Normalize tags into python lists
    df["mood_tags"] = df["mood_tags"].apply(parse_tags_cell)
    df["context_tags"] = df["context_tags"].apply(parse_tags_cell)
    # Normalize types
    df["popularity"] = pd.to_numeric(df["popularity"], errors="coerce")
    df["release_date"] = df["release_date"].astype(str)
    # Drop rows without youtube id (cannot play)
    df["youtube_video_id"] = df["youtube_video_id"].astype(str)
    df = df[df["youtube_video_id"].str.len() > 0]
    # Dedup by track_id (keep first)
    df["track_id"] = df["track_id"].astype(str)
    df = df.drop_duplicates(subset=["track_id"], keep="first").reset_index(drop=True)
    return df

def extract_taxonomy(df: pd.DataFrame) -> dict:
    genres = sorted({str(x).strip() for x in df["genre"].dropna().unique() if str(x).strip() and str(x).strip().lower()!="nan"})
    sub_genres = sorted({str(x).strip() for x in df["sub_genre"].dropna().unique() if str(x).strip() and str(x).strip().lower()!="nan"})
    mood_c = Counter()
    ctx_c = Counter()
    for cell in df["mood_tags"].tolist():
        for t in cell:
            mood_c[str(t).strip()] += 1
    for cell in df["context_tags"].tolist():
        for t in cell:
            ctx_c[str(t).strip()] += 1
    return {
        "genre_in": genres,
        "sub_genre_in": sub_genres,
        "mood_tags_in": sorted(mood_c.keys()),
        "context_tags_in": sorted(ctx_c.keys()),
        "top_moods": mood_c.most_common(30),
        "top_contexts": ctx_c.most_common(30),
    }

def main():
    meta = load_csv(META_PATH)
    test = load_csv(TEST_PATH)
    prepared = build_prepared_catalog(meta, test)

    # Save catalog
    pkl_path = OUT_DIR / "prepared_catalog.pkl"
    csv_path = OUT_DIR / "prepared_catalog.csv"
    prepared.to_pickle(pkl_path)
    # For CSV, store tags as JSON strings
    csv_df = prepared.copy()
    csv_df["mood_tags"] = csv_df["mood_tags"].apply(lambda xs: json.dumps(xs, ensure_ascii=False))
    csv_df["context_tags"] = csv_df["context_tags"].apply(lambda xs: json.dumps(xs, ensure_ascii=False))
    csv_df.to_csv(csv_path, index=False)

    # Save taxonomy
    tax = extract_taxonomy(prepared)
    (OUT_DIR / "taxonomy_allowed_values.json").write_text(json.dumps({
        "genre_in": tax["genre_in"],
        "sub_genre_in": tax["sub_genre_in"],
        "mood_tags_in": tax["mood_tags_in"],
        "context_tags_in": tax["context_tags_in"],
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    print("✅ Build completed:")
    print(f"- {pkl_path}")
    print(f"- {csv_path}")
    print(f"- {OUT_DIR / 'taxonomy_allowed_values.json'}")

if __name__ == "__main__":
    main()
