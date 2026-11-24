import time
from celery import Celery

celery_app=Celery("workout_tasks", broker="redis://localhost:6379/1", backend="redis://localhost:6379/1")

@celery_app.task
def send_celery_notification(email: str, workouts_title: str):
    print(f"Message sent: {email}")
    time.sleep(5)
    print(f"successful sending {workouts_title}")
    return "done"