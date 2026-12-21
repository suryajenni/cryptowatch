from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = ROOT / "exports"
SEED = 42

def norm_symbol(series):
    return series.astype("string").str.upper().str.replace(r"[-_]?USD$", "", regex=True).str.replace(r"^\$", "", regex=True).str.strip()

def clean_prices():
    p = pd.read_csv(DATA / "prices_daily.csv")
    p["symbol"] = norm_symbol(p["symbol"])
    p["date"] = pd.to_datetime(p["date"], format="mixed", errors="coerce")
    for col in ["open", "high", "low", "close", "volume_usd"]:
        p[col] = pd.to_numeric(p[col].astype(str).str.replace(r"[$,]", "", regex=True), errors="coerce")
    p = p.dropna(subset=["symbol", "date", "close", "volume_usd"])
    med = p.groupby("symbol")["close"].transform("median")
    ratio = p["close"] / med
    for factor in (100, 1000):
        high = (ratio > 20) & ((p["close"] / factor / med).between(.3, 3))
        low = (ratio < 1 / 20) & ((p["close"] * factor / med).between(.3, 3))
        p.loc[high, ["open", "high", "low", "close"]] /= factor
        p.loc[low, ["open", "high", "low", "close"]] *= factor
        ratio = p["close"] / med
    p = p[p["volume_usd"] > 0].copy()
    swap = p["high"] < p["low"]
    p.loc[swap, ["high", "low"]] = p.loc[swap, ["low", "high"]].to_numpy()
    p = p.drop_duplicates(["symbol", "date"], keep="last").sort_values(["symbol", "date"])
    p = p[p.groupby("symbol")["close"].transform(lambda s: s.ne(s.shift()))]
    return p

def score_posts():
    posts = pd.read_csv(DATA / "posts.csv")
    lex = pd.read_csv(DATA / "sentiment_lexicon.csv")
    lookup = dict(zip(lex["word"].astype(str).str.lower(), pd.to_numeric(lex["score"])))
    posts["language"] = posts["language"].fillna("").astype(str).str.lower()
    posts["text"] = posts["text"].fillna("").astype(str)
    age = pd.to_numeric(posts["account_age_days"], errors="coerce")
    followers = pd.to_numeric(posts["followers"], errors="coerce")
    posts["is_bot"] = (age < 60) & (followers < 150)
    posts = posts[posts["language"].eq("en") & ~posts["is_bot"]].copy()
    posts["tokens"] = posts["text"].str.lower().str.findall(r"[a-z0-9']+")
    posts["score"] = posts["tokens"].map(lambda xs: sum(lookup.get(x, 0) for x in xs))
    posts["compound"] = posts["score"] / (posts["score"].abs() + 3)
    posts["date"] = pd.to_datetime(posts["timestamp_utc"], format="mixed", errors="coerce", utc=True).dt.date
    posts["symbol"] = posts["coin_mentions"].fillna("").str.split(r"[,;| ]+")
    return posts.explode("symbol").assign(symbol=lambda x: norm_symbol(x["symbol"]))

def build():
    np.random.seed(SEED)
    prices = clean_prices()
    posts = score_posts()
    symbols = sorted(prices["symbol"].dropna().unique())
    days = pd.date_range("2025-01-01", "2026-06-30", freq="D")
    grid = pd.MultiIndex.from_product([symbols, days], names=["symbol", "date"]).to_frame(index=False)
    panel = grid.merge(prices, on=["symbol", "date"], how="left", validate="one_to_one")
    panel["missing_price"] = panel["close"].isna()
    panel = panel.sort_values(["symbol", "date"])
    panel["return"] = panel.groupby("symbol")["close"].transform(lambda s: np.log(s / s.shift()).where(panel.loc[s.index, "date"].diff().dt.days.eq(1)))
    panel["vol_7d"] = panel.groupby("symbol")["return"].transform(lambda s: s.rolling(7, min_periods=4).std())
    panel["vol_30d"] = panel.groupby("symbol")["return"].transform(lambda s: s.rolling(30, min_periods=10).std())
    daily = posts.groupby(["symbol", "date"], as_index=False).agg(n_posts=("post_id", "nunique"), avg_score=("compound", "mean"), pos_share=("compound", lambda s: (s > .1).mean()), neg_share=("compound", lambda s: (s < -.1).mean()))
    daily["date"] = pd.to_datetime(daily["date"])
    panel = panel.merge(daily, on=["symbol", "date"], how="left").fillna({"n_posts": 0, "avg_score": 0, "pos_share": 0, "neg_share": 0})
    panel["trusted"] = panel["n_posts"] >= 3
    panel["sent_lag1"] = panel.groupby("symbol")["avg_score"].shift(1)
    panel["sent_lag2"] = panel.groupby("symbol")["avg_score"].shift(2)
    panel["sent_roll7"] = panel.groupby("symbol")["avg_score"].transform(lambda s: s.rolling(7, min_periods=3).mean())
    panel["return_lag1"] = panel.groupby("symbol")["return"].shift(1)
    panel["return_next"] = panel.groupby("symbol")["return"].shift(-1)
    OUT.mkdir(exist_ok=True)
    panel.to_csv(OUT / "coin_day.csv", index=False)
    daily.to_csv(OUT / "daily_sentiment.csv", index=False)
    posts.to_csv(OUT / "posts_scored.csv", index=False)
    print("panel", panel.shape)
    print("missing price days", int(panel["missing_price"].sum()))
    print("exports written to", OUT)

if __name__ == "__main__":
    if not (DATA / "prices_daily.csv").exists():
        print("Missing CSV files in", DATA)
    else:
        build()
