-- Migration: 002_create_vets
-- Creates the vets table

CREATE TABLE IF NOT EXISTS vets (
    id              UUID                        NOT NULL DEFAULT gen_random_uuid() PRIMARY KEY,
    first_name      VARCHAR(100)                NOT NULL,
    last_name       VARCHAR(100)                NOT NULL,
    clinic_name     VARCHAR(200),
    email           VARCHAR(255)                UNIQUE,
    phone           VARCHAR(50),
    license_number  VARCHAR(100)                NOT NULL UNIQUE,
    created_at      TIMESTAMP WITH TIME ZONE    NOT NULL DEFAULT now(),
    updated_at      TIMESTAMP WITH TIME ZONE    NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_vets_license_number ON vets (license_number);

CREATE TRIGGER trg_vets_updated_at
    BEFORE UPDATE ON vets
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();
