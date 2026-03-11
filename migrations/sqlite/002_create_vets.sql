-- Migration: 002_create_vets
-- Creates the vets table

CREATE TABLE IF NOT EXISTS vets (
    id              TEXT    NOT NULL PRIMARY KEY,  -- UUID stored as TEXT
    first_name      TEXT    NOT NULL,
    last_name       TEXT    NOT NULL,
    clinic_name     TEXT,
    email           TEXT    UNIQUE,
    phone           TEXT,
    license_number  TEXT    NOT NULL UNIQUE,
    created_at      TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    updated_at      TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

CREATE INDEX IF NOT EXISTS idx_vets_license_number ON vets (license_number);

-- Auto-update updated_at on row modification
CREATE TRIGGER IF NOT EXISTS trg_vets_updated_at
    AFTER UPDATE ON vets
    FOR EACH ROW
BEGIN
    UPDATE vets
    SET updated_at = strftime('%Y-%m-%dT%H:%M:%SZ', 'now')
    WHERE id = OLD.id;
END;
