from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from django.core.management import call_command
import logging 

logger = logging.getLogger(__name__)

def setup_scheduler():
    scheduler = BackgroundScheduler()

    scheduler.add_job(
        lambda: call_command('check_deadlines'),
        trigger=CronTrigger(hour=8, minute=0),
        id='check_deadlines',
        replace_existing=True
    )

    logging.basicConfig(
        filename='C:/Users/ACER/Desktop/скфу/Междисциплинарный практикум/smart_diary/smart_diary/check_deadlines.log',
        level=logging.INFO,
        format='%(asctime)s - %(message)s'
    )

    scheduler.start()
    return scheduler