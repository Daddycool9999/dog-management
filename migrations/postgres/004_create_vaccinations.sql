-- Migration: 004_create_vaccinations
-- Creates the vaccinations catalog table

CREATE TABLE IF NOT EXISTS vaccinations (
    id                      UUID                        NOT NULL DEFAULT gen_random_uuid() PRIMARY KEY,
    name                    VARCHAR(200)                NOT NULL UNIQUE,
    description             TEXT,
    manufacturer            VARCHAR(200),
    typical_validity_months INTEGER                     CHECK (typical_validity_months > 0),
    created_at              TIMESTAMP WITH TIME ZONE    NOT NULL DEFAULT now(),
    updated_at              TIMESTAMP WITH TIME ZONE    NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_vaccinations_name ON vaccinations (name);

CREATE TRIGGER trg_vaccinations_updated_at
    BEFORE UPDATE ON vaccinations
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();
