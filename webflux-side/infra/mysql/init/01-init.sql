CREATE TABLE IF NOT EXISTS attractions
(
    id
    BIGINT
    AUTO_INCREMENT
    PRIMARY
    KEY,
    title
    VARCHAR
(
    255
) NOT NULL,
    latitude DOUBLE NOT NULL,
    longitude DOUBLE NOT NULL,
    category VARCHAR
(
    50
) NOT NULL,
    score BIGINT NOT NULL,
    counter INT NOT NULL DEFAULT 100,
    created_at DATETIME NOT NULL,
    INDEX idx_attractions_created_at
(
    created_at
)
    );

INSERT INTO attractions (title, latitude, longitude, category, score, counter, created_at)
SELECT CONCAT('attraction-', month_no, '-', seq),
       33 + RAND() * 5,
       126 + RAND() * 5,
       ELT(FLOOR(1 + RAND() * 4), 'history', 'nature', 'culture', 'festival'),
       FLOOR(RAND() * 10000),
       100,
       DATE_ADD(
               STR_TO_DATE(CONCAT('2025-', LPAD(month_no, 2, '0'), '-01'), '%Y-%m-%d'),
               INTERVAL FLOOR(RAND() * DAY(LAST_DAY(STR_TO_DATE(CONCAT('2025-', LPAD(month_no, 2, '0'), '-01'), '%Y-%m-%d')))) DAY
    )
FROM (SELECT 1 month_no
      UNION ALL
      SELECT 2
      UNION ALL
      SELECT 3
      UNION ALL
      SELECT 4
      UNION ALL
      SELECT 5
      UNION ALL
      SELECT 6
      UNION ALL
      SELECT 7
      UNION ALL
      SELECT 8
      UNION ALL
      SELECT 9
      UNION ALL
      SELECT 10
      UNION ALL
      SELECT 11
      UNION ALL
      SELECT 12) months
         CROSS JOIN (SELECT a.N + b.N * 10 + c.N * 100 + d.N * 1000 AS seq
                     FROM (SELECT 0 N
                           UNION ALL
                           SELECT 1
                           UNION ALL
                           SELECT 2
                           UNION ALL
                           SELECT 3
                           UNION ALL
                           SELECT 4
                           UNION ALL
                           SELECT 5
                           UNION ALL
                           SELECT 6
                           UNION ALL
                           SELECT 7
                           UNION ALL
                           SELECT 8
                           UNION ALL
                           SELECT 9) a,
                          (SELECT 0 N
                           UNION ALL
                           SELECT 1
                           UNION ALL
                           SELECT 2
                           UNION ALL
                           SELECT 3
                           UNION ALL
                           SELECT 4
                           UNION ALL
                           SELECT 5
                           UNION ALL
                           SELECT 6
                           UNION ALL
                           SELECT 7
                           UNION ALL
                           SELECT 8
                           UNION ALL
                           SELECT 9) b,
                          (SELECT 0 N
                           UNION ALL
                           SELECT 1
                           UNION ALL
                           SELECT 2
                           UNION ALL
                           SELECT 3
                           UNION ALL
                           SELECT 4
                           UNION ALL
                           SELECT 5
                           UNION ALL
                           SELECT 6
                           UNION ALL
                           SELECT 7
                           UNION ALL
                           SELECT 8
                           UNION ALL
                           SELECT 9) c,
                          (SELECT 0 N
                           UNION ALL
                           SELECT 1
                           UNION ALL
                           SELECT 2
                           UNION ALL
                           SELECT 3
                           UNION ALL
                           SELECT 4
                           UNION ALL
                           SELECT 5
                           UNION ALL
                           SELECT 6
                           UNION ALL
                           SELECT 7
                           UNION ALL
                           SELECT 8
                           UNION ALL
                           SELECT 9) d) numbers
WHERE NOT EXISTS (SELECT 1
                  FROM attractions LIMIT 1);