import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pc_mania.settings')

app = Celery('pc_mania')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()