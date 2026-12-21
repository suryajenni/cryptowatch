SELECT symbol AS coin, trade_date AS day, close_price AS close
FROM prices_daily
WHERE close_price IS NOT NULL
ORDER BY close_price DESC
LIMIT 10;

SELECT DISTINCT p.symbol AS coin, p.trade_date AS day, s.avg_score AS sentiment
FROM prices_daily p
LEFT JOIN daily_sentiment s ON s.symbol = p.symbol AND s.trade_date = p.trade_date
WHERE p.trade_date >= '2025-10-01'
ORDER BY p.trade_date, p.symbol;

SELECT source, COUNT(*) AS posts, AVG(compound) AS mean_mood
FROM posts_scored
WHERE is_bot = 0
GROUP BY source
HAVING COUNT(*) >= 10
ORDER BY posts DESC;

WITH trusted AS (
  SELECT symbol, day_no, avg_score
  FROM daily_sentiment
  WHERE n_posts >= 3
), tomorrow AS (
  SELECT p.symbol, p.day_no,
         p.close_price / NULLIF(n.close_price, 0) - 1 AS next_return
  FROM prices_daily p
  INNER JOIN prices_daily n
    ON n.symbol = p.symbol AND n.day_no = p.day_no + 1
)
SELECT t.symbol AS coin,
       COUNT(*) AS trusted_days,
       AVG(t.avg_score) AS mean_sentiment,
       AVG(m.next_return) AS mean_next_return
FROM trusted t
INNER JOIN tomorrow m ON m.symbol = t.symbol AND m.day_no = t.day_no
GROUP BY t.symbol
ORDER BY mean_next_return DESC;

WITH ranked AS (
  SELECT symbol, trade_date, close_price,
         LAG(close_price) OVER (PARTITION BY symbol ORDER BY day_no) AS prior_close
  FROM prices_daily
)
SELECT symbol AS coin, trade_date AS day,
       close_price / NULLIF(prior_close, 0) - 1 AS daily_return
FROM ranked
WHERE prior_close IS NOT NULL
ORDER BY daily_return ASC
LIMIT 20;

WITH sentiment AS (
  SELECT symbol, trade_date, day_no, avg_score,
         LAG(avg_score) OVER (PARTITION BY symbol ORDER BY day_no) AS prior_score,
         AVG(avg_score) OVER (
           PARTITION BY symbol ORDER BY day_no
           ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
         ) AS moving_avg_7
  FROM daily_sentiment
)
SELECT * FROM sentiment
ORDER BY symbol, day_no;
