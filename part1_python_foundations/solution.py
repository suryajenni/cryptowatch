"""Offline CryptoWatch Part 1 solution.  No network access is used."""
from __future__ import annotations
import csv, math, re
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SEED = 42

def load_table(path, name, max_rows=None):
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for i, row in enumerate(csv.DictReader(fh)):
            if max_rows is not None and i >= max_rows: break
            rows.append({k: (v if v is not None else "") for k, v in row.items()})
    return rows

def clean_symbol(value):
    return re.sub(r"[-_]?USD$", "", (value or "").strip().upper()).lstrip("$")

def parse_date(value):
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y"):
        try: return datetime.strptime(value.strip(), fmt).date()
        except (ValueError, AttributeError): pass
    return None

def number(value):
    try:
        x = float(str(value).replace(",", "").replace("$", "").strip())
        return x if math.isfinite(x) else None
    except (TypeError, ValueError): return None

def clean_prices(rows):
    counts = Counter(); parsed = []
    for row in rows:
        symbol, day = clean_symbol(row.get("symbol")), parse_date(row.get("date"))
        nums = {k: number(row.get(k)) for k in ("open", "high", "low", "close", "volume_usd")}
        if not symbol or day is None: counts["parse_failures"] += 1; continue
        parsed.append({**row, "symbol": symbol, "date": day, **nums})
    medians = {}
    for symbol in {r["symbol"] for r in parsed}:
        vals = sorted(r["close"] for r in parsed if r["symbol"] == symbol and r["close"] is not None)
        medians[symbol] = vals[len(vals)//2] if vals else None
    fixed = []
    for r in parsed:
        median = medians.get(r["symbol"]); close = r["close"]
        if close is None or median is None: counts["missing_close"] += 1; continue
        if close > median * 20 or close < median / 20:
            for factor in (100, 1000):
                candidate = close / factor if close > median else close * factor
                if median * .3 <= candidate <= median * 3:
                    for k in ("open", "high", "low", "close"): r[k] = r[k] / factor if close > median else r[k] * factor
                    counts["unit_fixed"] += 1; break
            else: counts["unit_dropped"] += 1; continue
        if r["volume_usd"] is None or r["volume_usd"] <= 0: counts["zero_volume"] += 1; continue
        if r["high"] is not None and r["low"] is not None and r["high"] < r["low"]:
            r["high"], r["low"] = r["low"], r["high"]; counts["high_low_swapped"] += 1
        fixed.append(r)
    dedup = {}
    for r in fixed: dedup[(r["symbol"], r["date"])] = r
    counts["duplicates_removed"] = len(fixed) - len(dedup)
    ordered = sorted(dedup.values(), key=lambda r: (r["symbol"], r["date"]))
    previous = {}
    out = []
    for r in ordered:
        key = r["symbol"]
        if previous.get(key) == r["close"]: counts["stale_dropped"] += 1; continue
        previous[key] = r["close"]; out.append(r)
    return out, counts

def build_lexicon(rows):
    return {r.get("word", "").strip().lower(): number(r.get("score")) or 0.0 for r in rows if r.get("word", "").strip()}

def build_modifiers(rows):
    return {r.get("word", "").strip().lower(): (r.get("type", "").strip().lower(), number(r.get("factor")) or 1.0) for r in rows if r.get("word", "").strip()}

def score_text(text, lexicon, modifiers):
    tokens = re.findall(r"[a-z0-9']+", (text or "").lower())
    total = hits = 0.0
    for i, token in enumerate(tokens):
        if token not in lexicon: continue
        value = lexicon[token]; hits += 1
        factor = 1.0
        for prev in tokens[max(0, i-2):i]:
            if prev in modifiers:
                kind, f = modifiers[prev]
                if kind in ("negator", "negation"): value *= -1
                elif kind == "intensifier": factor *= f
                elif kind == "dampener": factor *= f
        total += value * factor
    compound = total / (abs(total) + 3) if total else 0.0
    return {"total": total, "hits": int(hits), "compound": compound, "label": "positive" if compound > .1 else "negative" if compound < -.1 else "neutral"}

def clean_posts(rows):
    out, seen = [], set(); counts = Counter()
    for row in rows:
        text = re.sub(r"\s+", " ", (row.get("text") or "").strip())
        key = (row.get("post_id", "").strip(),)
        norm = text.lower(); coins = tuple(sorted(set(clean_symbol(x) for x in re.split(r"[,;| ]+", row.get("coin_mentions", "")) if clean_symbol(x))))
        if key in seen: counts["exact_duplicates"] += 1; continue
        seen.add(key)
        age, followers = number(row.get("account_age_days")), number(row.get("followers"))
        out.append({**row, "text": text, "coin_mentions": coins, "source": (row.get("source") or "unknown").strip().lower(), "language": (row.get("language") or "").strip().lower(), "is_bot": bool(age is not None and followers is not None and age < 60 and followers < 150), "_norm": norm})
    return out, counts

def main():
    print(f"CryptoWatch Part 1 | seed={SEED} | data={DATA}")
    required = ["prices_daily.csv", "posts.csv", "sentiment_lexicon.csv", "modifiers.csv", "coins.csv"]
    missing = [x for x in required if not (DATA / x).exists()]
    if missing: print("Copy the supplied CSV files into data/; missing:", ", ".join(missing)); return
    prices, pc = clean_prices(load_table(DATA / "prices_daily.csv", "prices"))
    posts, qc = clean_posts(load_table(DATA / "posts.csv", "posts"))
    lexicon, modifiers = build_lexicon(load_table(DATA / "sentiment_lexicon.csv", "lexicon")), build_modifiers(load_table(DATA / "modifiers.csv", "modifiers"))
    print(f"clean prices={len(prices)} counts={dict(pc)}")
    print(f"clean posts={len(posts)} counts={dict(qc)} lexicon={len(lexicon)} modifiers={len(modifiers)}")
    scored = [score_text(p["text"], lexicon, modifiers) for p in posts if p["language"] == "en" and not p["is_bot"]]
    print("scored posts:", len(scored), "labels:", Counter(s["label"] for s in scored))

if __name__ == "__main__": main()
