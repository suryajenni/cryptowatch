DROP TABLE IF EXISTS posts_scored;
DROP TABLE IF EXISTS daily_sentiment;
DROP TABLE IF EXISTS prices_daily;
DROP TABLE IF EXISTS coins;
CREATE TABLE coins (symbol TEXT PRIMARY KEY, name TEXT NOT NULL, category TEXT);
CREATE TABLE prices_daily (symbol TEXT NOT NULL REFERENCES coins(symbol), trade_date TEXT NOT NULL, day_no INTEGER NOT NULL, open_price REAL, high_price REAL, low_price REAL, close_price REAL, volume_usd REAL, PRIMARY KEY(symbol, trade_date));
CREATE TABLE daily_sentiment (symbol TEXT NOT NULL REFERENCES coins(symbol), trade_date TEXT NOT NULL, day_no INTEGER NOT NULL, n_posts INTEGER NOT NULL, avg_score REAL, pos_share REAL, neg_share REAL, avg_score_all REAL, PRIMARY KEY(symbol, trade_date));
CREATE TABLE posts_scored (post_id TEXT PRIMARY KEY, symbol TEXT, post_date TEXT NOT NULL, post_hour INTEGER, source TEXT, is_bot INTEGER NOT NULL, raw_score REAL, compound REAL, label TEXT);
