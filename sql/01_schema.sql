
create table activities (
  id       SERIAL PRIMARY KEY,
  name     VARCHAR(50) NOT NULL UNIQUE,
  category VARCHAR(30) NOT NULL
);

create table   companions (
  id   Serial  PRIMARY KEY,
  name Varchar (50) NOT NULL UNIQUE
);

create table responses (
  id            serial PRIMARY KEY,
  age           integer     NOT NULL CHECK (age Between 6 AND 18),
  grade         integer      NOT NULL CHECK (grade between 1 AND 11),
  free_day      varchar(20)  NOT NULL CHECK (free_day IN
    ('Bazar ertəsi', 'Çərşənbə axşamı', 'Çərşənbə', 'Cümə axşamı', 'Cümə', 'Şənbə', 'Bazar')),
  activity_id   integer      NOT NULL REFERENCES activities(id),
  companion_id  integer     NOT NULL REFERENCES companions(id),
  hours_per_day numeric(3,1) NOT NULL CHECK (hours_per_day between 0 and 12),
  satisfaction  integer      NOT NULL CHECK (satisfaction  Between 1 and 5),
  created_at    TIMESTAMP DEFAULT NOW()   
);

insert into activities (name, category) VALUES
  ('Futbol', 'Aktiv'), ('Velosiped sürmək', 'Aktiv'),
  ('Şahmat', 'Sakit'), ('Kitab oxumaq', 'Sakit'),
  ('Video oyunlar', 'Rəqəmsal'), ('Proqramlaşdırma', 'Rəqəmsal'),
  ('Musiqi', 'Yaradıcı'), ('Rəsm çəkmək', 'Yaradıcı');

insert into companions (name) VALUES
  ('Özüm tək'), ('Ailə üzvü'), ('Sinif yoldaşım'), ('Qonşuluqdakı dostlar'), ('Digər');

  SELECT * FROM activities;
