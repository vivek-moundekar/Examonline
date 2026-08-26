release: python backend/manage.py migrate
web: gunicorn --chdir backend Examonline.wsgi --log-file -
