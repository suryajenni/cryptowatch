# CryptoWatch — Real-Time Market Sentiment Tracker

CryptoWatch analyses the supplied frozen snapshot of synthetic crypto prices and social/news posts. It is deliberately offline: no API keys, scraping, machine learning, NLP packages, or live-data calls are required.

## Repository layout

```text
cryptowatch/
├── README.md
├── requirements.txt
├── part1_python_foundations/
│   ├── README.md
│   ├── solution.py
│   └── data/
├── part2_numpy_pandas/
│   ├── README.md
│   ├── solution.py
│   └── data/
├── part3_visualization_eda/
│   ├── README.md
│   ├── solution.py
│   └── data/
└── part4_sql/
    ├── README.md
    ├── schema.sql
    ├── queries.sql
    └── data/
```

Copy the five supplied CSV files into each Part's `data/` directory. Each Part is intentionally self-contained so it can be graded independently.

## Install and run

```bash
python -m pip install -r requirements.txt
python part1_python_foundations/solution.py
python part2_numpy_pandas/solution.py
python part3_visualization_eda/solution.py
sqlite3 cryptowatch.db < part4_sql/schema.sql
sqlite3 cryptowatch.db < part4_sql/queries.sql
```

The scripts use a deterministic seed of 42, save charts under `part3_visualization_eda/charts/`, and write tidy exports under `part4_sql/data/` when the source files are present.

## Interpretation guardrails

The dataset is synthetic and frozen at 30 June 2026. Results can describe association in this sample, but they cannot establish that sentiment causes price changes or predict live markets. Returns are only computed across consecutive UTC calendar days; gaps are never silently converted into multi-day returns.

## Optional live-data design note

For a live version, prices would come from a public market-data endpoint and headlines from public RSS feeds, with rate-limit handling, retries, schema validation, UTC normalisation, duplicate detection, bot checks, and a versioned definition of a “day”. The full cleaning pipeline should be rerun after every ingestion because live sources change units, timestamps, identifiers, and duplicate behaviour. Sentiment thresholds must be revalidated before acting on them because the frozen sample’s class balance and language may not represent current markets.
