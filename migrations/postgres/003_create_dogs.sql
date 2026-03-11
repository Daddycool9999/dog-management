-- Migration: 003_create_dogs
-- Creates the dogs table (depends on owners)

CREATE TYPE dog_sex AS ENUM ('male', 'female', 'unknown');

CREATE TABLE IF NOT EXISTS dogs (
    id                  UUID                        NOT NULL DEFAULT gen_random_uuid() PRIMARY KEY,
    name                VARCHAR(100)                NOT NULL,
    breed               VARCHAR(100),
    date_of_birth       DATE,
    sex                 dog_sex,
    weight_kg           NUMERIC(6, 2)               CHECK (weight_kg > 0),
    microchip_number    VARCHAR(50)                 UNIQUE,
    owner_id            UUID                        NOT NULL REFERENCES owners (id) ON DELETE RESTRICT ON UPDATE CASCADE,
    created_at          TIMESTAMP WITH TIME ZONE    NOT NULL DEFAULT now(),
    updated_at          TIMESTAMP WITH TIME ZONE    NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_dogs_owner_id         ON dogs (owner_id);
CREATE INDEX IF NOT EXISTS idx_dogs_microchip_number ON dogs (microchip_number);

CREATE TRIGGER trg_dogs_updated_at
    BEFORE UPDATE ON dogs
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();
