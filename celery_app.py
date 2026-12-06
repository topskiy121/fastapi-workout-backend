import time
from celery import Celery

celery_app=Celery("workout_tasks", broker="redis://localhost:6379/1", backend="redis://localhost:6379/1")

@celery_app.task(bind=True, max_retries=3)
def send_celery_notification(self ,email: str, workouts_title: str):
    try:
        print(f"Message sent: {email}")
        time.sleep(5)
        print(f"successful sending {workouts_title}")
        return "done"
    except Exception as exc:
        print("Случилась ошибка, идет повтор")
        raise self.retry(exc=exc,countdown=3)