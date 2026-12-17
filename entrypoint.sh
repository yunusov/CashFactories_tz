#!/bin/sh
set -e

# Ждём готовности PostgreSQL
until python -c "
import os, psycopg2, sys
try:
    conn = psycopg2.connect(
        dbname=os.getenv('POSTGRES_DB', 'pc_production'),
        user=os.getenv('POSTGRES_USER', 'user'),
        password=os.getenv('POSTGRES_PASSWORD', 'password'),
        host=os.getenv('POSTGRES_HOST', 'db'),
        port=os.getenv('POSTGRES_PORT', '5432')
    )
    conn.close()
except Exception as e:
    print('PostgreSQL is unavailable:', e)
    sys.exit(1)
" 2>/dev/null; do
  echo "PostgreSQL is unavailable - sleeping"
  sleep 2
done

echo "PostgreSQL is up - running migrations"
python /app/personal_calendar/manage.py migrate

echo "Creating superuser"
if ! python /app/personal_calendar/manage.py shell -c "from django.contrib.auth import get_user_model; User = get_user_model(); exit(0 if User.objects.filter(username='admin').exists() else 1)" 2>/dev/null; then
  echo "Django createsuperuser"
  DJANGO_SUPERUSER_USERNAME=admin DJANGO_SUPERUSER_EMAIL=admin@example.com DJANGO_SUPERUSER_PASSWORD=StrongPassword123 python /app/personal_calendar/manage.py createsuperuser --noinput
fi

echo "Starting gunicorn with args: $@"   # <-- отладка
exec "$@"
