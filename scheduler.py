from apscheduler.schedulers.background import BackgroundScheduler
from services import run_all_prompts

scheduler = BackgroundScheduler(daemon=True)

def scheduled_job(app):
    """Job function that runs within the app context."""
    with app.app_context():
        print("Running scheduled job to check AI mentions...")
        run_all_prompts()
        print("Scheduled job finished.")

def init_scheduler(app):
    """Initializes and starts the scheduler."""
    if not scheduler.get_jobs():
        scheduler.add_job(
            func=scheduled_job,
            trigger='interval',
            days=1,  # Run once per day
            args=[app]
        )
        print("Scheduler initialized. Job will run daily.")
    if not scheduler.running:
        scheduler.start()