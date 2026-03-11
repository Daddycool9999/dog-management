-- Migration: 003_create_dogs
-- Creates the dogs table (depends on owners)

CREATE TABLE IF NOT EXISTS dogs (
    id                  TEXT        NOT NULL PRIMARY KEY,  -- UUID stored as TEXT
    name                TEXT        NOT NULL,
    breed               TEXT,
    date_of_birth       TEXT,       -- ISO 8601 date: YYYY-MM-DD
    sex                 TEXT        CHECK (sex IN ('male', 'female', 'unknown')),
    weight_kg           REAL,
    microchip_number    TEXT        UNIQUE,
    owner_id            TEXT        NOT NULL REFERENCES owners (id) ON DELETE RESTRICT ON UPDATE CASCADE,
    created_at          TEXT        NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    updated_at          TEXT        NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

CREATE INDEX IF NOT EXISTS idx_dogs_owner_id         ON dogs (owner_id);
CREATE INDEX IF NOT EXISTS idx_dogs_microchip_number ON dogs (microchip_number);

-- Auto-update updated_at on row modification
CREATE TRIGGER IF NOT EXISTS trg_dogs_updated_at
    AFTER UPDATE ON dogs
    FOR EACH ROW
BEGIN
    UPDATE dogs
    SET updated_at = strftime('%Y-%m-%dT%H:%M:%SZ', 'now')
    WHERE id = OLD.id;
END;
