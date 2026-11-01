
Create or replace view v_responses as
Select r.id,
       r.age,
       r.grade,
       r.free_day,
       a.name as activity,
       a.category as activity_category,
       c.name as companion,
       r.hours_per_day,
       r.satisfaction,
       r.created_at,
       r.created_at::date as created_date
from responses r
Join activities a on a.id = r.activity_id
Join companions c on c.id = r.companion_id;
