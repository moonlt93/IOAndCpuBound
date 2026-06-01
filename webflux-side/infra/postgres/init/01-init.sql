CREATE TABLE IF NOT EXISTS attractions
(
    id
    BIGSERIAL
    PRIMARY
    KEY,
    title
    VARCHAR
(
    255
) NOT NULL,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    category VARCHAR
(
    50
) NOT NULL,
    score BIGINT NOT NULL,
    counter INT NOT NULL DEFAULT 100,
    created_at TIMESTAMP NOT NULL
    );

CREATE INDEX IF NOT EXISTS idx_attractions_created_at
    ON attractions(created_at);

INSERT INTO attractions (title, latitude, longitude, category, score, counter, created_at)
SELECT CONCAT('attraction-', month_no, '-', seq),
       33 + random() * 5,
       126 + random() * 5,
       (ARRAY['history', 'nature', 'culture', 'festival'])[floor(random() * 4 + 1)],
    floor(random() * 10000)::BIGINT,
    100,
    make_date(2025, month_no, 1)
        + (
            floor(
                random() * extract(day from (
                    make_date(2025, month_no, 1)
                    + interval '1 month'
                    - interval '1 day'
                ))
            )::INT
        ) * interval '1 day'
FROM generate_series(1, 12) AS month_no
    CROSS JOIN generate_series(0, 9999) AS seq
WHERE NOT EXISTS (
    SELECT 1 FROM attractions LIMIT 1
    );