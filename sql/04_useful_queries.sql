-- ƏLAVƏ: SQL öyrəndiklərini göstərən sorğular (təqdimatda canlı göstərə bilərsən)

-- 1) Ən populyar hobbilər
SELECT a.name, COUNT(*) AS say
FROM responses r JOIN activities a ON a.id = r.activity_id
GROUP BY a.name ORDER BY say DESC;

-- 2) Hansı hobbidən ən çox məmnunluq var?
SELECT a.name, ROUND(AVG(r.satisfaction), 2) AS orta_memnunluq, COUNT(*) AS say
FROM responses r JOIN activities a ON a.id = r.activity_id
GROUP BY a.name HAVING COUNT(*) >= 2
ORDER BY orta_memnunluq DESC;

-- 3) Siniflər üzrə orta saat
SELECT grade, ROUND(AVG(hours_per_day), 1) AS orta_saat
FROM responses GROUP BY grade ORDER BY grade;

-- 4) Boş gün bölgüsü
SELECT free_day, COUNT(*) FROM responses GROUP BY free_day ORDER BY COUNT(*) DESC;

-- 5) Kateqoriya üzrə (Aktiv/Sakit/Rəqəmsal/Yaradıcı)
SELECT activity_category, COUNT(*) FROM v_responses GROUP BY activity_category;
