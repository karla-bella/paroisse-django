web: python manage.py collectstatic --noinput && waitress-serve --host=0.0.0.0 --port=${PORT:-8000} config.wsgi:application
