-- Data Admiral: Final Layihəsi (boş vaxt sorğusu)
-- PostgreSQL (Neon). İcra: Neon SQL Editor və ya DBeaver.

CREATE TABLE activities (
  id       SERIAL PRIMARY KEY,
  name     VARCHAR(50) NOT NULL UNIQUE,
  category VARCHAR(30) NOT NULL
);

CREATE TABLE companions (
  id   SERIAL PRIMARY KEY,
  name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE responses (
  id            SERIAL PRIMARY KEY,
  age           INTEGER      NOT NULL CHECK (age BETWEEN 6 AND 18),
  grade         INTEGER      NOT NULL CHECK (grade BETWEEN 1 AND 11),
  free_day      VARCHAR(20)  NOT NULL CHECK (free_day IN
                ('Bazar ertəsi','Çərşənbə axşamı','Çərşənbə','Cümə axşamı','Cümə','Şənbə','Bazar')),
  activity_id   INTEGER      NOT NULL REFERENCES activities(id),
  companion_id  INTEGER      NOT NULL REFERENCES companions(id),
  hours_per_day NUMERIC(3,1) NOT NULL CHECK (hours_per_day BETWEEN 0 AND 12),
  satisfaction  INTEGER      NOT NULL CHECK (satisfaction BETWEEN 1 AND 5),
  created_at    TIMESTAMP DEFAULT NOW()
);

INSERT INTO activities (name, category) VALUES
  ('Futbol','Aktiv'), ('Velosiped sürmək','Aktiv'),
  ('Şahmat','Sakit'), ('Kitab oxumaq','Sakit'),
  ('Video oyunlar','Rəqəmsal'), ('Proqramlaşdırma','Rəqəmsal'),
  ('Musiqi','Yaradıcı'), ('Rəsm çəkmək','Yaradıcı');

INSERT INTO companions (name) VALUES
  ('Özüm tək'), ('Ailə üzvü'), ('Sinif yoldaşım'), ('Qonşuluqdakı dostlar'), ('Digər');

-- PLUS: Power BI üçün hazır birləşmiş görünüş (JOIN bir dəfə burada edilir)
CREATE VIEW responses_full AS
SELECT r.id, r.age, r.grade, r.free_day,
       a.name AS activity, a.category,
       c.name AS companion,
       r.hours_per_day, r.satisfaction,
       r.created_at, r.created_at::date AS created_date
FROM responses r
JOIN activities a ON a.id = r.activity_id
JOIN companions c ON c.id = r.companion_id;
