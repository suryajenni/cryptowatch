from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parent
EXPORTS = ROOT.parent / "part2_numpy_pandas" / "exports"
DB = ROOT / "cryptowatch.db"

def main():
    con = sqlite3.connect(DB)
    con.executescript((ROOT / "schema.sql").read_text(encoding="utf-8"))
    con.commit()
    coin_day = pd.read_csv(EXPORTS / "coin_day.csv")
    daily = pd.read_csv(EXPORTS / "daily_sentiment.csv")
    daily["symbol"] = daily["symbol"].astype("string").str.strip()
    daily = daily[daily["symbol"].notna() & daily["symbol"].ne("")]
    posts = pd.read_csv(EXPORTS / "posts_scored.csv")
    coins = pd.DataFrame({"symbol": sorted(coin_day["symbol"].dropna().unique())})
    coins["name"] = coins["symbol"]; coins["category"] = "crypto"
    coins.to_sql("coins", con, if_exists="append", index=False)
    prices = coin_day.dropna(subset=["close"])[["symbol","date","open","high","low","close","volume_usd"]].copy()
    prices.columns = ["symbol","trade_date","open_price","high_price","low_price","close_price","volume_usd"]
    prices["day_no"] = pd.factorize(prices["trade_date"])[0] + 1
    prices[["symbol","trade_date","day_no","open_price","high_price","low_price","close_price","volume_usd"]].to_sql("prices_daily", con, if_exists="append", index=False)
    daily["day_no"] = pd.factorize(daily["date"])[0] + 1
    daily["avg_score_all"] = daily["avg_score"]
    daily.rename(columns={"date":"trade_date"})[["symbol","trade_date","day_no","n_posts","avg_score","pos_share","neg_share","avg_score_all"]].to_sql("daily_sentiment", con, if_exists="append", index=False)
    keep = ["post_id","symbol","date","source","is_bot","score","compound"]
    posts = posts[[c for c in keep if c in posts]].rename(columns={"date":"post_date","score":"raw_score"})
    if "post_id" not in posts: posts["post_id"] = range(len(posts))
    if "symbol" not in posts: posts["symbol"] = None
    for col, default in [("source", "unknown"), ("is_bot", 0), ("raw_score", 0), ("compound", 0)]:
        if col not in posts: posts[col] = default
    posts["post_date"] = posts.get("post_date", "").fillna("").astype(str)
    posts = posts.drop_duplicates("post_id", keep="first")
    posts["post_hour"] = None; posts["label"] = None
    posts[["post_id","symbol","post_date","post_hour","source","is_bot","raw_score","compound","label"]].to_sql("posts_scored", con, if_exists="append", index=False)
    con.close(); print("SQLite database created:", DB)

if __name__ == "__main__": main()
