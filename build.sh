#!/usr/bin/env bash
# Render build step (free plan has no shell and no pre-deploy command, so everything runs here).
set -o errexit
pip install --upgrade pip
pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate --no-input
python manage.py seed_content      # safe to repeat: only creates what is missing
python manage.py ensure_admin      # creates your admin login from environment variables
