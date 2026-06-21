-- ============================================================
--  Netflix Content Intelligence Platform
--  30 Interview-Level SQL Queries
--  Table: netflix_titles  (cleaned CSV imported as SQL table)
-- ============================================================

-- ─────────────────────────────────────────────
-- SECTION 1: BASIC AGGREGATIONS
-- ─────────────────────────────────────────────

-- Q1: Count of Movies vs Shows
SELECT type, COUNT(*) AS total_count
FROM netflix_titles
GROUP BY type
ORDER BY total_count DESC;

-- Q2: Average IMDb score by content type
SELECT type,
       ROUND(AVG(imdb_score), 2) AS avg_imdb,
       ROUND(AVG(tmdb_score), 2) AS avg_tmdb
FROM netflix_titles
GROUP BY type;

-- Q3: Total content released per decade
SELECT decade, COUNT(*) AS content_count
FROM netflix_titles
GROUP BY decade
ORDER BY decade;

-- Q4: Top 10 genres by average success score
SELECT primary_genre,
       COUNT(*)                           AS total,
       ROUND(AVG(success_score), 2)       AS avg_success,
       ROUND(AVG(imdb_score), 2)          AS avg_imdb
FROM netflix_titles
GROUP BY primary_genre
ORDER BY avg_success DESC
LIMIT 10;

-- Q5: Top 10 producing countries by content volume
SELECT primary_country,
       COUNT(*) AS total_titles
FROM netflix_titles
GROUP BY primary_country
ORDER BY total_titles DESC
LIMIT 10;

-- Q6: Runtime distribution buckets
SELECT
    CASE
        WHEN runtime < 30  THEN 'Short (<30 min)'
        WHEN runtime < 60  THEN 'Medium (30–59 min)'
        WHEN runtime < 120 THEN 'Standard (60–119 min)'
        ELSE 'Long (120+ min)'
    END AS runtime_bucket,
    COUNT(*) AS count
FROM netflix_titles
WHERE type = 'MOVIE'
GROUP BY runtime_bucket
ORDER BY count DESC;

-- Q7: Content added per release year (last 10 years)
SELECT release_year, COUNT(*) AS titles
FROM netflix_titles
WHERE release_year >= 2013
GROUP BY release_year
ORDER BY release_year;

-- Q8: Age certification breakdown
SELECT age_certification,
       COUNT(*) AS count,
       ROUND(AVG(imdb_score), 2) AS avg_imdb
FROM netflix_titles
GROUP BY age_certification
ORDER BY count DESC;

-- ─────────────────────────────────────────────
-- SECTION 2: SUBQUERIES
-- ─────────────────────────────────────────────

-- Q9: Titles with above-average IMDb score
SELECT title, type, primary_genre, imdb_score
FROM netflix_titles
WHERE imdb_score > (SELECT AVG(imdb_score) FROM netflix_titles)
ORDER BY imdb_score DESC
LIMIT 20;

-- Q10: Best performing country (highest avg success_score)
SELECT primary_country, ROUND(AVG(success_score), 2) AS avg_score
FROM netflix_titles
WHERE primary_country IN (
    SELECT primary_country
    FROM netflix_titles
    GROUP BY primary_country
    HAVING COUNT(*) >= 30
)
GROUP BY primary_country
ORDER BY avg_score DESC
LIMIT 10;

-- Q11: Genres that outperform the global average success score
SELECT primary_genre,
       ROUND(AVG(success_score), 2) AS avg_score
FROM netflix_titles
GROUP BY primary_genre
HAVING AVG(success_score) > (SELECT AVG(success_score) FROM netflix_titles)
ORDER BY avg_score DESC;

-- Q12: Most recent title per genre (subquery approach)
SELECT t.primary_genre, t.title, t.release_year, t.imdb_score
FROM netflix_titles t
WHERE t.release_year = (
    SELECT MAX(t2.release_year)
    FROM netflix_titles t2
    WHERE t2.primary_genre = t.primary_genre
)
ORDER BY t.primary_genre;

-- ─────────────────────────────────────────────
-- SECTION 3: CTEs (Common Table Expressions)
-- ─────────────────────────────────────────────

-- Q13: CTE – Genre-level summary with volume filter
WITH genre_stats AS (
    SELECT
        primary_genre,
        COUNT(*)                     AS total,
        ROUND(AVG(imdb_score), 2)    AS avg_imdb,
        ROUND(AVG(success_score), 2) AS avg_success,
        ROUND(MAX(success_score), 2) AS max_success
    FROM netflix_titles
    GROUP BY primary_genre
    HAVING COUNT(*) >= 50
)
SELECT *
FROM genre_stats
ORDER BY avg_success DESC;

-- Q14: CTE – YoY content growth rate
WITH yearly AS (
    SELECT release_year, COUNT(*) AS cnt
    FROM netflix_titles
    WHERE release_year >= 2010
    GROUP BY release_year
),
growth AS (
    SELECT
        release_year,
        cnt,
        LAG(cnt) OVER (ORDER BY release_year) AS prev_cnt
    FROM yearly
)
SELECT
    release_year,
    cnt,
    prev_cnt,
    ROUND(100.0 * (cnt - prev_cnt) / NULLIF(prev_cnt, 0), 1) AS growth_pct
FROM growth;

-- Q15: CTE – Country tier classification
WITH country_volume AS (
    SELECT primary_country, COUNT(*) AS total
    FROM netflix_titles
    GROUP BY primary_country
),
tiered AS (
    SELECT *,
        CASE
            WHEN total >= 500 THEN 'Tier 1 (500+)'
            WHEN total >= 100 THEN 'Tier 2 (100–499)'
            WHEN total >= 30  THEN 'Tier 3 (30–99)'
            ELSE 'Tier 4 (<30)'
        END AS country_tier
    FROM country_volume
)
SELECT country_tier, COUNT(*) AS countries, SUM(total) AS total_titles
FROM tiered
GROUP BY country_tier;

-- Q16: CTE – Top 3 genres per country
WITH ranked_genres AS (
    SELECT
        primary_country,
        primary_genre,
        COUNT(*) AS cnt,
        RANK() OVER (PARTITION BY primary_country ORDER BY COUNT(*) DESC) AS rnk
    FROM netflix_titles
    GROUP BY primary_country, primary_genre
)
SELECT primary_country, primary_genre, cnt
FROM ranked_genres
WHERE rnk <= 3
  AND primary_country IN ('US','IN','GB','JP','KR')
ORDER BY primary_country, rnk;

-- ─────────────────────────────────────────────
-- SECTION 4: WINDOW FUNCTIONS
-- ─────────────────────────────────────────────

-- Q17: ROW_NUMBER – Rank all titles by success_score per genre
SELECT
    title,
    primary_genre,
    success_score,
    ROW_NUMBER() OVER (PARTITION BY primary_genre ORDER BY success_score DESC) AS row_num
FROM netflix_titles
ORDER BY primary_genre, row_num
LIMIT 50;

-- Q18: RANK – Rank titles by IMDb score overall (handles ties)
SELECT
    title,
    type,
    imdb_score,
    RANK() OVER (ORDER BY imdb_score DESC) AS imdb_rank
FROM netflix_titles
LIMIT 30;

-- Q19: DENSE_RANK – Dense rank by success_score per type
SELECT
    title,
    type,
    success_score,
    DENSE_RANK() OVER (PARTITION BY type ORDER BY success_score DESC) AS dense_rnk
FROM netflix_titles
ORDER BY type, dense_rnk
LIMIT 40;

-- Q20: LAG – Compare each title's IMDb score to previous year's average
WITH yearly_avg AS (
    SELECT release_year,
           ROUND(AVG(imdb_score), 2) AS avg_imdb
    FROM netflix_titles
    GROUP BY release_year
)
SELECT
    release_year,
    avg_imdb,
    LAG(avg_imdb) OVER (ORDER BY release_year)                        AS prev_year_avg,
    ROUND(avg_imdb - LAG(avg_imdb) OVER (ORDER BY release_year), 2)  AS diff
FROM yearly_avg
ORDER BY release_year;

-- Q21: LEAD – Next year's average IMDb score forecast reference
WITH yearly_avg AS (
    SELECT release_year,
           ROUND(AVG(imdb_score), 2) AS avg_imdb
    FROM netflix_titles
    GROUP BY release_year
)
SELECT
    release_year,
    avg_imdb,
    LEAD(avg_imdb) OVER (ORDER BY release_year) AS next_year_avg
FROM yearly_avg
ORDER BY release_year;

-- Q22: NTILE – Divide all titles into 4 performance quartiles
SELECT
    title,
    success_score,
    NTILE(4) OVER (ORDER BY success_score) AS quartile,
    CASE NTILE(4) OVER (ORDER BY success_score)
        WHEN 1 THEN 'Low'
        WHEN 2 THEN 'Below Average'
        WHEN 3 THEN 'Above Average'
        WHEN 4 THEN 'High'
    END AS performance_tier
FROM netflix_titles
ORDER BY quartile DESC
LIMIT 40;

-- Q23: Running total of titles released each year
SELECT
    release_year,
    COUNT(*)                                               AS yearly_count,
    SUM(COUNT(*)) OVER (ORDER BY release_year)             AS running_total
FROM netflix_titles
GROUP BY release_year
ORDER BY release_year;

-- Q24: Moving 3-year average IMDb score
WITH yearly AS (
    SELECT release_year, ROUND(AVG(imdb_score), 2) AS avg_imdb
    FROM netflix_titles
    GROUP BY release_year
)
SELECT
    release_year,
    avg_imdb,
    ROUND(AVG(avg_imdb) OVER (ORDER BY release_year ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS moving_avg_3yr
FROM yearly
ORDER BY release_year;

-- Q25: Percentile rank of each title within its genre
SELECT
    title,
    primary_genre,
    imdb_score,
    ROUND(PERCENT_RANK() OVER (PARTITION BY primary_genre ORDER BY imdb_score), 3) AS pct_rank
FROM netflix_titles
ORDER BY primary_genre, pct_rank DESC
LIMIT 50;

-- ─────────────────────────────────────────────
-- SECTION 5: JOINS & ADVANCED QUERIES
-- ─────────────────────────────────────────────

-- Q26: JOIN – Netflix titles with top billed actor
-- (Assumes credits table imported as netflix_credits)
SELECT
    t.title,
    t.type,
    t.imdb_score,
    c.name  AS top_actor
FROM netflix_titles t
JOIN netflix_credits c
  ON t.id = c.id
WHERE c.role = 'ACTOR'
  AND c.person_id IN (
      SELECT person_id
      FROM netflix_credits
      GROUP BY person_id
      ORDER BY COUNT(*) DESC
      LIMIT 50
  )
ORDER BY t.imdb_score DESC
LIMIT 30;

-- Q27: JOIN – Director with most high-scoring content
SELECT
    c.name          AS director,
    COUNT(*)        AS total_directed,
    ROUND(AVG(t.imdb_score), 2) AS avg_imdb,
    ROUND(AVG(t.success_score), 2) AS avg_success
FROM netflix_titles t
JOIN netflix_credits c ON t.id = c.id
WHERE c.role = 'DIRECTOR'
GROUP BY c.name
HAVING COUNT(*) >= 5
ORDER BY avg_success DESC
LIMIT 20;

-- Q28: Genre performance by decade (pivot-style)
SELECT
    decade,
    ROUND(AVG(CASE WHEN primary_genre = 'drama'      THEN imdb_score END), 2) AS drama_avg,
    ROUND(AVG(CASE WHEN primary_genre = 'comedy'     THEN imdb_score END), 2) AS comedy_avg,
    ROUND(AVG(CASE WHEN primary_genre = 'action'     THEN imdb_score END), 2) AS action_avg,
    ROUND(AVG(CASE WHEN primary_genre = 'thriller'   THEN imdb_score END), 2) AS thriller_avg,
    ROUND(AVG(CASE WHEN primary_genre = 'horror'     THEN imdb_score END), 2) AS horror_avg
FROM netflix_titles
WHERE release_year >= 1990
GROUP BY decade
ORDER BY decade;

-- Q29: Top 5 titles per success_score quartile
WITH quartiled AS (
    SELECT *,
        NTILE(4) OVER (ORDER BY success_score) AS quartile
    FROM netflix_titles
),
ranked AS (
    SELECT *,
        ROW_NUMBER() OVER (PARTITION BY quartile ORDER BY success_score DESC) AS rn
    FROM quartiled
)
SELECT quartile, title, primary_genre, success_score, imdb_score
FROM ranked
WHERE rn <= 5
ORDER BY quartile DESC, success_score DESC;

-- Q30: Content diversity index per country
-- (count of distinct genres / total titles = variety ratio)
WITH country_diversity AS (
    SELECT
        primary_country,
        COUNT(*)                                          AS total_titles,
        COUNT(DISTINCT primary_genre)                     AS distinct_genres,
        ROUND(1.0 * COUNT(DISTINCT primary_genre) / COUNT(*), 4) AS diversity_ratio,
        ROUND(AVG(success_score), 2)                      AS avg_success
    FROM netflix_titles
    GROUP BY primary_country
    HAVING COUNT(*) >= 20
)
SELECT *,
    RANK() OVER (ORDER BY diversity_ratio DESC) AS diversity_rank
FROM country_diversity
ORDER BY diversity_rank
LIMIT 20;