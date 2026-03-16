-- =========================================
-- TABLE 1: SPECIES
-- =========================================

CREATE TABLE species (
  id SERIAL PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  scientific_name VARCHAR(255) NOT NULL,
  family VARCHAR(255) NOT NULL,
  conservation_status VARCHAR(100) NOT NULL,
  wingspan_cm NUMERIC(5,2)
);

-- Insert species data
INSERT INTO species (name, scientific_name, family, conservation_status, wingspan_cm)
VALUES
('House Sparrow', 'Passer domesticus', 'Passeridae', 'Least Concern', 21.0),
('European Robin', 'Erithacus rubecula', 'Muscicapidae', 'Least Concern', 22.5),
('Barn Owl', 'Tyto alba', 'Tytonidae', 'Least Concern', 95.0),
('White Stork', 'Ciconia ciconia', 'Ciconiidae', 'Least Concern', 195.0);


-- =========================================
-- TABLE 2: BIRDS
-- =========================================

CREATE TABLE birds (
  id SERIAL PRIMARY KEY,
  nickname VARCHAR(255) NOT NULL,
  ring_code VARCHAR(100) UNIQUE NOT NULL,
  age INTEGER NOT NULL,
  species_id INTEGER NOT NULL,
  FOREIGN KEY (species_id) REFERENCES species(id) ON DELETE RESTRICT
);

-- Insert birds
INSERT INTO birds (nickname, ring_code, age, species_id)
VALUES
('Pip', 'SPARROW-001', 2, 1),
('Rusty', 'ROBIN-001', 1, 2),
('Ghost', 'OWL-001', 4, 3),
('Cloud', 'STORK-001', 6, 4);


-- =========================================
-- TABLE 3: BIRDSPOTTING
-- =========================================

CREATE TABLE birdspotting (
  id SERIAL PRIMARY KEY,
  bird_id INTEGER NOT NULL,
  spotted_at TIMESTAMP NOT NULL,
  location VARCHAR(255) NOT NULL,
  observer_name VARCHAR(255) NOT NULL,
  notes TEXT NULL,
  FOREIGN KEY (bird_id) REFERENCES birds(id) ON DELETE CASCADE
);

-- Insert observation records
INSERT INTO birdspotting (bird_id, spotted_at, location, observer_name, notes)
VALUES
(1, '2026-03-01 08:15:00', 'Brussels Park', 'Nina Peeters', 'Seen near the fountain'),
(1, '2026-03-02 09:40:00', 'Ghent Riverside', 'Lars Mertens', 'Feeding on breadcrumbs'),
(2, '2026-03-02 07:55:00', 'Antwerp Zoo Garden', 'Emma Janssens', 'Singing from a low branch'),
(3, '2026-03-03 21:10:00', 'Ardennes Forest Edge', 'Tom Wouters', 'Hunting at dusk'),
(4, '2026-03-04 12:25:00', 'Leuven Wetlands', 'Sofie Claes', 'Resting close to the marsh');


-- =========================================
-- QUERY 1: Species with a large wingspan
-- =========================================

SELECT *
FROM species
WHERE wingspan_cm > 50
ORDER BY wingspan_cm DESC
LIMIT 2;


-- =========================================
-- QUERY 2: Birds with their species
-- =========================================

SELECT 
  birds.nickname,
  birds.ring_code,
  species.name AS species_name
FROM birds
JOIN species ON birds.species_id = species.id;


-- =========================================
-- QUERY 3: Number of sightings per bird
-- =========================================

SELECT 
  birds.id,
  species.name,
  birds.ring_code,
  COUNT(*) AS sightings_number
FROM birds
JOIN species ON birds.species_id = species.id
JOIN birdspotting ON birdspotting.bird_id = birds.id
GROUP BY birds.id, species.name, birds.ring_code
ORDER BY sightings_number DESC;