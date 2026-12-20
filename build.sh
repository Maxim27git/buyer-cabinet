#!/usr/bin/env bash
# Сборка на Render: зависимости + статика для whitenoise.
set -o errexit

pip install --upgrade pip
pip install -r requirements.txt
python manage.py collectstatic --no-input
