# Dog Management System — Entity Relationship Diagram

## Overview

The schema is a 3NF-normalized relational model covering dogs, their owners, veterinarians, vaccination catalog entries, and the many-to-many relationship between dogs and vaccinations (administered by a specific vet).

---

## Entity Relationship Diagram (ASCII)

```
┌──────────────────────┐          ┌───────────────────────────┐
│        owners        │          │           vets            │
├──────────────────────┤          ├───────────────────────────┤
│ id (PK, UUID)        │          │ id (PK, UUID)             │
│ first_name           │          │ first_name                │
│ last_name            │          │ last_name                 │
│ email (UNIQUE)       │          │ clinic_name               │
│ phone                │          │ email (UNIQUE)            │
│ address              │          │ phone                     │
│ created_at           │          │ license_number (UNIQUE)   │
│ updated_at           │          │ created_at                │
└──────────┬───────────┘          │ updated_at                │
           │ 1                    └─────────────┬─────────────┘
           │                                    │ 1
           │ N                                  │ N
┌──────────▼───────────┐     ┌──────────────────▼──────────────────┐
│         dogs         │     │           dog_vaccinations           │
├──────────────────────┤     ├─────────────────────────────────────┤
│ id (PK, UUID)        │     │ id (PK, UUID)                       │
│ name                 │ 1   │ dog_id (FK → dogs.id)               │
│ breed                ├────►│ vaccination_id (FK → vaccinations.id)│
│ date_of_birth        │ N   │ vet_id (FK → vets.id)               │
│ sex                  │     │ administered_at                      │
│ weight_kg            │     │ expires_at                          │
│ microchip_number     │     │ batch_number                        │
│ owner_id (FK)        │     │ notes                               │
│ created_at           │     │ created_at                          │
│ updated_at           │     │ updated_at                          │
└──────────────────────┘     └──────────────────┬──────────────────┘
                                                 │ N
                                                 │ 1
                              ┌──────────────────▼──────────────────┐
                              │           vaccinations               │
                              ├─────────────────────────────────────┤
                              │ id (PK, UUID)                       │
                              │ name (UNIQUE)                       │
                              │ description                         │
                              │ manufacturer                        │
                              │ typical_validity_months             │
                              │ created_at                          │
                              │ updated_at                          │
                              └─────────────────────────────────────┘
```

---

## Table Definitions

### `owners`

Stores the human owners of dogs.

| Column       | Type                     | Constraints                  | Description                    |
|--------------|--------------------------|------------------------------|--------------------------------|
| `id`         | UUID                     | PK, NOT NULL, default auto   | Surrogate primary key          |
| `first_name` | VARCHAR(100)             | NOT NULL                     | Owner's first name             |
| `last_name`  | VARCHAR(100)             | NOT NULL                     | Owner's last name              |
| `email`      | VARCHAR(255)             | NOT NULL, UNIQUE             | Contact email (login identity) |
| `phone`      | VARCHAR(50)              | nullable                     | Contact phone number           |
| `address`    | TEXT                     | nullable                     | Postal/mailing address         |
| `created_at` | TIMESTAMP WITH TIME ZONE | NOT NULL, default now()      | Record creation timestamp      |
| `updated_at` | TIMESTAMP WITH TIME ZONE | NOT NULL, default now()      | Last modification timestamp    |

**Indexes:** `idx_owners_email`

---

### `vets`

Stores licensed veterinarians who administer vaccinations.

| Column           | Type                     | Constraints                  | Description                        |
|------------------|--------------------------|------------------------------|------------------------------------|
| `id`             | UUID                     | PK, NOT NULL, default auto   | Surrogate primary key              |
| `first_name`     | VARCHAR(100)             | NOT NULL                     | Vet's first name                   |
| `last_name`      | VARCHAR(100)             | NOT NULL                     | Vet's last name                    |
| `clinic_name`    | VARCHAR(200)             | nullable                     | Practice or clinic name            |
| `email`          | VARCHAR(255)             | UNIQUE, nullable             | Contact email                      |
| `phone`          | VARCHAR(50)              | nullable                     | Contact phone                      |
| `license_number` | VARCHAR(100)             | NOT NULL, UNIQUE             | Official veterinary license number |
| `created_at`     | TIMESTAMP WITH TIME ZONE | NOT NULL, default now()      | Record creation timestamp          |
| `updated_at`     | TIMESTAMP WITH TIME ZONE | NOT NULL, default now()      | Last modification timestamp        |

**Indexes:** `idx_vets_license_number`

---

### `dogs`

Stores individual dogs. Each dog belongs to exactly one owner.

| Column              | Type                     | Constraints                                    | Description                           |
|---------------------|--------------------------|------------------------------------------------|---------------------------------------|
| `id`                | UUID                     | PK, NOT NULL, default auto                     | Surrogate primary key                 |
| `name`              | VARCHAR(100)             | NOT NULL                                       | Dog's name                            |
| `breed`             | VARCHAR(100)             | nullable                                       | Dog's breed                           |
| `date_of_birth`     | DATE                     | nullable                                       | Date of birth                         |
| `sex`               | ENUM/TEXT                | CHECK IN ('male','female','unknown'), nullable  | Biological sex                        |
| `weight_kg`         | NUMERIC(6,2)             | CHECK > 0, nullable                            | Weight in kilograms                   |
| `microchip_number`  | VARCHAR(50)              | UNIQUE, nullable                               | ISO microchip identifier              |
| `owner_id`          | UUID                     | NOT NULL, FK → owners(id)                      | Owning person                         |
| `created_at`        | TIMESTAMP WITH TIME ZONE | NOT NULL, default now()                        | Record creation timestamp             |
| `updated_at`        | TIMESTAMP WITH TIME ZONE | NOT NULL, default now()                        | Last modification timestamp           |

**Foreign key behavior:** `owner_id` ON DELETE RESTRICT, ON UPDATE CASCADE
**Indexes:** `idx_dogs_owner_id`, `idx_dogs_microchip_number`

---

### `vaccinations`

Catalog of known vaccination types (reference/lookup table).

| Column                    | Type                     | Constraints                  | Description                                   |
|---------------------------|--------------------------|------------------------------|-----------------------------------------------|
| `id`                      | UUID                     | PK, NOT NULL, default auto   | Surrogate primary key                         |
| `name`                    | VARCHAR(200)             | NOT NULL, UNIQUE             | Canonical vaccine name (e.g. "Rabies")        |
| `description`             | TEXT                     | nullable                     | Clinical description or notes                 |
| `manufacturer`            | VARCHAR(200)             | nullable                     | Pharmaceutical manufacturer                   |
| `typical_validity_months` | INTEGER                  | CHECK > 0, nullable          | Typical validity window in months             |
| `created_at`              | TIMESTAMP WITH TIME ZONE | NOT NULL, default now()      | Record creation timestamp                     |
| `updated_at`              | TIMESTAMP WITH TIME ZONE | NOT NULL, default now()      | Last modification timestamp                   |

**Indexes:** `idx_vaccinations_name`

---

### `dog_vaccinations`

Join table recording each administration of a vaccination to a dog by a vet. Resolves the many-to-many relationship between `dogs` and `vaccinations`.

| Column           | Type                     | Constraints                                     | Description                                |
|------------------|--------------------------|-------------------------------------------------|--------------------------------------------|
| `id`             | UUID                     | PK, NOT NULL, default auto                      | Surrogate primary key                      |
| `dog_id`         | UUID                     | NOT NULL, FK → dogs(id)                         | Dog that received the vaccine              |
| `vaccination_id` | UUID                     | NOT NULL, FK → vaccinations(id)                 | Vaccine administered                       |
| `vet_id`         | UUID                     | NOT NULL, FK → vets(id)                         | Vet who administered it                    |
| `administered_at`| DATE                     | NOT NULL                                        | Date of administration                     |
| `expires_at`     | DATE                     | CHECK > administered_at, nullable               | Expiry date (NULL = no tracked expiry)     |
| `batch_number`   | VARCHAR(100)             | nullable                                        | Vaccine vial/batch reference               |
| `notes`          | TEXT                     | nullable                                        | Clinical notes                             |
| `created_at`     | TIMESTAMP WITH TIME ZONE | NOT NULL, default now()                         | Record creation timestamp                  |
| `updated_at`     | TIMESTAMP WITH TIME ZONE | NOT NULL, default now()                         | Last modification timestamp                |

**Foreign key behavior:**
- `dog_id` ON DELETE CASCADE, ON UPDATE CASCADE (delete vaccinations when dog is deleted)
- `vaccination_id` ON DELETE RESTRICT, ON UPDATE CASCADE
- `vet_id` ON DELETE RESTRICT, ON UPDATE CASCADE

**Indexes:** `idx_dog_vaccinations_dog_id`, `idx_dog_vaccinations_vaccination_id`, `idx_dog_vaccinations_vet_id`, `idx_dog_vaccinations_administered_at`

---

## Relationships Summary

| Relationship                             | Cardinality | Description                                         |
|------------------------------------------|-------------|-----------------------------------------------------|
| `owners` → `dogs`                        | 1 : N       | An owner may have many dogs                         |
| `dogs` → `dog_vaccinations`             | 1 : N       | A dog may have many vaccination records             |
| `vaccinations` → `dog_vaccinations`     | 1 : N       | A vaccine type may appear in many records           |
| `vets` → `dog_vaccinations`             | 1 : N       | A vet may administer many vaccinations              |
| `dogs` ↔ `vaccinations` (via join table)| M : N       | Dogs receive multiple vaccines; vaccines given to multiple dogs |

---

## Migration Files

```
migrations/
├── sqlite/
│   ├── 001_create_owners.sql
│   ├── 002_create_vets.sql
│   ├── 003_create_dogs.sql
│   ├── 004_create_vaccinations.sql
│   └── 005_create_dog_vaccinations.sql
└── postgres/
    ├── 001_create_owners.sql       (also defines set_updated_at() trigger function)
    ├── 002_create_vets.sql
    ├── 003_create_dogs.sql         (also defines dog_sex ENUM type)
    ├── 004_create_vaccinations.sql
    └── 005_create_dog_vaccinations.sql
```

### Running SQLite Migrations

```bash
for f in migrations/sqlite/*.sql; do sqlite3 your.db < "$f"; done
```

### Running PostgreSQL Migrations

```bash
for f in migrations/postgres/*.sql; do psql -d your_db -f "$f"; done
```

> **Note:** PostgreSQL migrations must be run in numeric order (001 → 005).
> Migration 001 defines the `set_updated_at()` trigger function reused by all subsequent migrations.
> Migration 003 defines the `dog_sex` ENUM type before creating the `dogs` table.

---

## Design Decisions

- **UUID primary keys** — All tables use UUIDs as surrogate PKs for distributed-safe, non-guessable identifiers.
- **`set_updated_at()` trigger** — Defined once in migration 001 (Postgres) and reused across all tables to ensure `updated_at` is always kept current automatically.
- **No cascading deletes on core entities** — Deleting an owner or vet is restricted if child rows exist, preventing accidental data loss. Dogs cascade-delete their vaccination records.
- **`dog_vaccinations` as a rich join table** — Beyond linking dogs and vaccines, it captures the administering vet, the date, batch number, expiry, and clinical notes — making it a full audit record of each vaccination event.
- **Vaccination catalog (`vaccinations`)** — Normalized separately so that the same vaccine name/manufacturer is not duplicated across thousands of dog records.
