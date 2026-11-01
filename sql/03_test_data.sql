-- ƏLAVƏ: YALNIZ TEST ÜÇÜN 40 saxta cavab (dashboard-u yoxlamaq üçün).
-- Real sorğuya başlamazdan ƏVVƏL mütləq təmizlə:
--     TRUNCATE responses RESTART IDENTITY;
INSERT INTO responses (age, grade, free_day, activity_id, companion_id,
                       hours_per_day, satisfaction, created_at)
SELECT g.age,
       LEAST(11, GREATEST(1, g.age - 6 + (random()*1)::int)),
       (ARRAY['Bazar ertəsi','Çərşənbə axşamı','Çərşənbə','Cümə axşamı','Cümə','Şənbə','Bazar'])[1 + (random()*6)::int],
       1 + (random()*7)::int,
       1 + (random()*4)::int,
       round((random()*4)::numeric, 1),
       1 + (random()*4)::int,
       NOW() - (random()*6 || ' days')::interval
FROM (SELECT 7 + (random()*10)::int AS age FROM generate_series(1, 40)) g;
