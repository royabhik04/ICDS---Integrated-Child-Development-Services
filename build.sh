#!/usr/bin/env bash
# Exit on error
set -o errexit

# Install python dependencies
pip install -r requirements.txt

# Collect static files into staticfiles directory
python manage.py collectstatic --no-input

# Run database migrations
python manage.py migrate

# Seed demo data (idempotent, safe on every deploy)
python manage.py seed_demo_data

