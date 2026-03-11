-- Migration: 001_create_owners
-- Creates the owners table

CREATE TABLE IF NOT EXISTS owners (
    id          TEXT        NOT NULL PRIMARY KEY,  -- UUID stored as TEXT
    first_name  TEXT        NOT NULL,
    last_name   TEXT        NOT NULL,
    email       TEXT        NOT NULL UNIQUE,
    phone       TEXT,
    address     TEXT,
    created_at  TEXT        NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    updated_at  TEXT        NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

CREATE INDEX IF NOT EXISTS idx_owners_email ON owners (email);

-- Auto-update updated_at on row modification
CREATE TRIGGER IF NOT EXISTS trg_owners_updated_at
    AFTER UPDATE ON owners
    FOR EACH ROW
BEGIN
    UPDATE owners
    SET updated_at = strftime('%Y-%m-%dT%H:%M:%SZ', 'now')
    WHERE id = OLD.id;
END;
