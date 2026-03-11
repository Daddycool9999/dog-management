-- Migration: 005_create_dog_vaccinations
-- Creates the dog_vaccinations join table (dogs ↔ vaccinations, administered by a vet)

CREATE TABLE IF NOT EXISTS dog_vaccinations (
    id              TEXT    NOT NULL PRIMARY KEY,  -- UUID stored as TEXT
    dog_id          TEXT    NOT NULL REFERENCES dogs        (id) ON DELETE CASCADE  ON UPDATE CASCADE,
    vaccination_id  TEXT    NOT NULL REFERENCES vaccinations(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    vet_id          TEXT    NOT NULL REFERENCES vets        (id) ON DELETE RESTRICT ON UPDATE CASCADE,
    administered_at TEXT    NOT NULL,  -- ISO 8601 date: YYYY-MM-DD
    expires_at      TEXT,              -- ISO 8601 date: YYYY-MM-DD (NULL = no expiry tracked)
    batch_number    TEXT,
    notes           TEXT,
    created_at      TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    updated_at      TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),

    CHECK (expires_at IS NULL OR expires_at > administered_at)
);

CREATE INDEX IF NOT EXISTS idx_dog_vaccinations_dog_id         ON dog_vaccinations (dog_id);
CREATE INDEX IF NOT EXISTS idx_dog_vaccinations_vaccination_id ON dog_vaccinations (vaccination_id);
CREATE INDEX IF NOT EXISTS idx_dog_vaccinations_vet_id         ON dog_vaccinations (vet_id);
CREATE INDEX IF NOT EXISTS idx_dog_vaccinations_administered_at ON dog_vaccinations (administered_at);

-- Auto-update updated_at on row modification
CREATE TRIGGER IF NOT EXISTS trg_dog_vaccinations_updated_at
    AFTER UPDATE ON dog_vaccinations
    FOR EACH ROW
BEGIN
    UPDATE dog_vaccinations
    SET updated_at = strftime('%Y-%m-%dT%H:%M:%SZ', 'now')
    WHERE id = OLD.id;
END;
