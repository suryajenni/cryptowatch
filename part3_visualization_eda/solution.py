from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parent
EXPORTS = ROOT.parent / "part2_numpy_pandas" / "exports"
CHARTS = ROOT / "charts"

def run():
    panel = pd.read_csv(EXPORTS / "coin_day.csv")
    panel["date"] = pd.to_datetime(panel["date"])
    panel = panel.sort_values(["symbol", "date"])
    CHARTS.mkdir(exist_ok=True)
    sns.set_theme(style="whitegrid")

    panel["rebased"] = panel["close"] / panel.groupby("symbol")["close"].transform("first") * 100
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.lineplot(data=panel, x="date", y="rebased", hue="symbol", ax=ax)
    ax.set(title="Crypto prices rebased to 100", ylabel="Index (start = 100)")
    fig.tight_layout(); fig.savefig(CHARTS / "prices_rebased.png", dpi=160); plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 5))
    sns.scatterplot(data=panel, x="avg_score", y="return", hue="symbol", alpha=.45, ax=ax)
    ax.set(title="Daily sentiment versus same-day return")
    fig.tight_layout(); fig.savefig(CHARTS / "sentiment_return.png", dpi=160); plt.close(fig)

    lag_corr = {}
    for lag in range(-7, 8):
        shifted = panel.groupby("symbol")["return"].shift(-lag)
        lag_corr[lag] = panel["avg_score"].corr(shifted)
    fig, ax = plt.subplots(figsize=(9, 4))
    pd.Series(lag_corr).plot(kind="bar", ax=ax)
    ax.axhline(0, color="black", linewidth=.8)
    ax.set(title="Sentiment/return lead-lag profile", xlabel="Lag k", ylabel="Correlation")
    fig.tight_layout(); fig.savefig(CHARTS / "lead_lag.png", dpi=160); plt.close(fig)

    corr = panel[["avg_score", "return", "return_next"]].corr()
    corr.to_csv(CHARTS / "correlations.csv")
    print("Charts saved to", CHARTS)
    print("correlation matrix written to", CHARTS / "correlations.csv")

if __name__ == "__main__":
    if not (EXPORTS / "coin_day.csv").exists():
        print("Run Part 2 first; missing", EXPORTS / "coin_day.csv")
    else:
        run()
