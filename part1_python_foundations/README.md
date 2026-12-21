# Part 1 — Python foundations and data structures

Place `prices_daily.csv`, `posts.csv`, `sentiment_lexicon.csv`, `modifiers.csv`, and `coins.csv` in `data/`. Run `python solution.py` from this folder or from the repository root. The implementation uses `pd.read_csv` only for loading; cleaning, lookups, record organisation, and scoring are ordinary Python.

Cleaning rules follow the brief: last duplicate `(symbol, date)` wins; prices more than 20× from the coin median are rescaled by 100 or 1,000 only when the corrected value is within 0.3×–3× of the median; stale prices and zero-volume rows are dropped; upside-down high/low pairs are swapped; missing calendar days are reported; exact duplicate posts keep the first; near-duplicate posts within 15 minutes are removed; bot-like accounts have age under 60 days and fewer than 150 followers; only cleaned English posts are scored.
