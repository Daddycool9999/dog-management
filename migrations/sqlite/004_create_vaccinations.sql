-- Migration: 004_create_vaccinations
-- Creates the vaccinations catalog table

CREATE TABLE IF NOT EXISTS vaccinations (
    id                      TEXT    NOT NULL PRIMARY KEY,  -- UUID stored as TEXT
    name                    TEXT    NOT NULL UNIQUE,
    description             TEXT,
    manufacturer            TEXT,
    typical_validity_months INTEGER CHECK (typical_validity_months > 0),
    created_at              TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    updated_at              TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

CREATE INDEX IF NOT EXISTS idx_vaccinations_name ON vaccinations (name);

-- Auto-update updated_at on row modification
CREATE TRIGGER IF NOT EXISTS trg_vaccinations_updated_at
    AFTER UPDATE ON vaccinations
    FOR EACH ROW
BEGIN
    UPDATE vaccinations
    SET updated_at = strftime('%Y-%m-%dT%H:%M:%SZ', 'now')
    WHERE id = OLD.id;
END;
