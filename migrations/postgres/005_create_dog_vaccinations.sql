-- Migration: 005_create_dog_vaccinations
-- Creates the dog_vaccinations join table (dogs ↔ vaccinations, administered by a vet)

CREATE TABLE IF NOT EXISTS dog_vaccinations (
    id              UUID                        NOT NULL DEFAULT gen_random_uuid() PRIMARY KEY,
    dog_id          UUID                        NOT NULL REFERENCES dogs        (id) ON DELETE CASCADE  ON UPDATE CASCADE,
    vaccination_id  UUID                        NOT NULL REFERENCES vaccinations(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    vet_id          UUID                        NOT NULL REFERENCES vets        (id) ON DELETE RESTRICT ON UPDATE CASCADE,
    administered_at DATE                        NOT NULL,
    expires_at      DATE,
    batch_number    VARCHAR(100),
    notes           TEXT,
    created_at      TIMESTAMP WITH TIME ZONE    NOT NULL DEFAULT now(),
    updated_at      TIMESTAMP WITH TIME ZONE    NOT NULL DEFAULT now(),

    CONSTRAINT chk_expires_after_administered CHECK (expires_at IS NULL OR expires_at > administered_at)
);

CREATE INDEX IF NOT EXISTS idx_dog_vaccinations_dog_id          ON dog_vaccinations (dog_id);
CREATE INDEX IF NOT EXISTS idx_dog_vaccinations_vaccination_id  ON dog_vaccinations (vaccination_id);
CREATE INDEX IF NOT EXISTS idx_dog_vaccinations_vet_id          ON dog_vaccinations (vet_id);
CREATE INDEX IF NOT EXISTS idx_dog_vaccinations_administered_at ON dog_vaccinations (administered_at);

CREATE TRIGGER trg_dog_vaccinations_updated_at
    BEFORE UPDATE ON dog_vaccinations
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();
