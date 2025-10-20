#!/bin/bash
# Create a new Alembic migration

if [ -z "$1" ]; then
    echo "Usage: ./create_migration.sh <migration_message>"
    exit 1
fi

alembic revision --autogenerate -m "$1"
echo "Migration created successfully!"
