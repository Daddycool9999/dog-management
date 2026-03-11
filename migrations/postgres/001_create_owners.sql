-- Migration: 001_create_owners
-- Creates the owners table

CREATE TABLE IF NOT EXISTS owners (
    id          UUID                        NOT NULL DEFAULT gen_random_uuid() PRIMARY KEY,
    first_name  VARCHAR(100)                NOT NULL,
    last_name   VARCHAR(100)                NOT NULL,
    email       VARCHAR(255)                NOT NULL UNIQUE,
    phone       VARCHAR(50),
    address     TEXT,
    created_at  TIMESTAMP WITH TIME ZONE    NOT NULL DEFAULT now(),
    updated_at  TIMESTAMP WITH TIME ZONE    NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_owners_email ON owners (email);

-- Function + trigger to auto-update updated_at
CREATE OR REPLACE FUNCTION set_updated_at()
    RETURNS TRIGGER
    LANGUAGE plpgsql AS
$$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_owners_updated_at
    BEFORE UPDATE ON owners
    FOR EACH ROW EXECUTE FUNCTION set_updated_at();
