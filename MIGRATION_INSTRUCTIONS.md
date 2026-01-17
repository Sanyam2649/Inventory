# Alembic Migration Instructions

## Setup Complete! ✅

Alembic has been configured for your FastAPI car bidding application.

## How to Use Alembic

### 1. Create Initial Migration

After setting up your models, create your first migration:

```bash
alembic revision --autogenerate -m "Initial migration"
```

This will:
- Scan your models (Admin, ProductDB, Bid)
- Generate a migration file in `alembic/versions/`
- Include all table creation statements

### 2. Review the Migration

Before applying, review the generated migration file in `alembic/versions/` to ensure it's correct.

### 3. Apply Migrations

Apply all pending migrations to your database:

```bash
alembic upgrade head
```

This will create all tables in your PostgreSQL database.

### 4. Create New Migrations

When you modify your models:

```bash
# Generate migration
alembic revision --autogenerate -m "Description of changes"

# Apply migration
alembic upgrade head
```

### 5. Rollback Migrations

If you need to rollback:

```bash
# Rollback one migration
alembic downgrade -1

# Rollback to specific revision
alembic downgrade <revision_id>

# Rollback all migrations
alembic downgrade base
```

### 6. Check Current Migration Status

```bash
alembic current
alembic history
```

## Important Notes

1. **Database URL**: Make sure your `.env` file has the correct `database_url` configured
2. **Models Import**: All models must be imported in `alembic/env.py` for autogenerate to work
3. **Never edit existing migrations**: Create new migrations instead
4. **Backup your database** before running migrations in production

## Current Models

The following models are configured:
- `Admin` (from `models.admin`)
- `ProductDB` (from `models.Product`)
- `Bid` (from `models.Product`)

All models inherit from `Base` which is imported in `alembic/env.py`.

