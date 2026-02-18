# mixsense_outputs/

This folder contains **local runtime assets** used by the demo:

Tracked in git (small, required for demo):
- `prepared_catalog.pkl` (demo catalog)
- `taxonomy_allowed_values.json` (allowed taxonomy for validation)
- `artist_aliases_ko.json` (optional alias map)

Not tracked / optional (ignored by `.gitignore`):
- raw exports under `./data/`
- personal listening logs (StreamingHistory*)
- derived personal signals like `artist_preference.csv`

To rebuild catalog/taxonomy from raw CSV:
```bash
python scripts/build_prepared_catalog.py
```
