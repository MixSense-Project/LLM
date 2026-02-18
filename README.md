# MixSense AI Search (LLM Intent Parser + Catalog Engine)

This repository contains a **safe, controllable** “AI Search” implementation for MixSense:

- The LLM is **not a recommender**. It is an **Intent Parser** that converts natural language → **structured JSON filters/weights**.
- The **catalog engine** (pandas-based in this repo) performs deterministic filtering/ranking over your catalog rows (`track_id`).
- Results are shown as **minimal cards**: **thumbnail + title + artist**. Clicking opens **YouTube** (copyright-safe playback).
- For “**What song is this?**” / lyric snippet / onomatopoeia queries, we do **YouTube search candidates (Top 3)** to avoid hallucinations.

## UX rules (hard-coded)

- Recommendation / search queries: **default 5 results**
- Song identification queries (“이 노래 뭐야?”): **Top 3 cap**
  - Even if the user says “10개”, identification remains **≤ 3**.

## Quickstart (macOS / Cursor)

### 1) Install dependencies
```bash
python3 -m pip install -U pip
pip install -r requirements.txt
```

### 2) Configure environment variables
Copy the example:
```bash
cp .env.example .env
```

Edit `.env`:
```bash
OPENAI_API_KEY="YOUR_OPENAI_API_KEY"
MIXSENSE_OPENAI_MODEL="gpt-4o-mini"
# Optional (recommended): enables external YouTube results as real cards (title/thumb/channel)
YOUTUBE_API_KEY="YOUR_YOUTUBE_DATA_API_KEY"
```

### 3) Run Streamlit UI
```bash
python3 -m streamlit run streamlit_app.py
```

Open: `http://localhost:8501`

## What you’ll see

- A search box where you can type:
  - “오늘 같이 햇빛 좋은 날 듣기 좋은 노래 추천해줘”
  - “비 오는 날 드라이브 R&B 잔잔한”
  - “노래 시작할 때 아 아 아… 다메다메 하는 노래 뭐야?”
- Results appear as **cards** (thumbnail / title / artist only).
- Clicking a card opens the YouTube watch page.

## Project structure

```
mixsense-llm-ai-search/
  streamlit_app.py                 # UI (cards)
  run_local.py                     # CLI demo (optional)
  src/mixsense_ai_search/          # Library code
  mixsense_outputs/                # Local assets (catalog + taxonomy)
  .env.example                     # Example env vars (DO NOT commit .env)
  requirements.txt
```

## Data / assets

For local demo, this repo ships with a prepared catalog:
- `mixsense_outputs/prepared_catalog.pkl`
- `mixsense_outputs/taxonomy_allowed_values.json`

⚠️ Do **not** commit raw exports / personal logs:
- `StreamingHistory*.csv`, playlist exports, etc.  
`.gitignore` already blocks these by default.

## Notes on “lyrics” / “find this song”
We do **not** fetch lyrics or quote lyrics in the UI. Without a licensed lyrics dataset, the safest approach is:
- Use the LLM to refine the query (short, searchable)
- Show **Top 3 YouTube candidates** for the user to click

This prevents the model from confidently outputting a wrong song title.

## Troubleshooting

- If Streamlit shows only a “YouTube search link” card for identification queries:
  - You likely don’t have `YOUTUBE_API_KEY` set in `.env`.
- If it says `parser mode: rule` (in `run_local.py`):
  - `OPENAI_API_KEY` is missing or not loaded.

---

## Docs in Korean

- See: **README.ko.md**
- Cursor guide: **README_CURSOR_KO.md**
