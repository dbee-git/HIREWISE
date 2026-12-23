-- Business question: Window: rolling 7-day application volume

WITH daily AS (SELECT applied_at AS day, COUNT(*) AS apps FROM applications GROUP BY 1)
SELECT day, apps,
 SUM(apps) OVER (ORDER BY day ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS rolling_7d,
 LAG(apps,7) OVER (ORDER BY day) AS apps_7d_ago
FROM daily ORDER BY day;
