import os
from celery import Celery

# Set default settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smartcalc.settings')

app = Celery('smartcalc')

# Load task config from Django settings
app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-discover task modules in all installed apps
app.autodiscover_tasks()

@app.task(bind=True, ignore_result=True)
def debug_task(self):
    print(f'Request: {self.request!r}')
