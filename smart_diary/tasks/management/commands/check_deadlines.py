from django.core.management.base import BaseCommand
from tasks.models import check_deadlines 

class Command(BaseCommand):
    help = 'Проверяет задачи с приближающимися дедлайнами и создает уведомления'

    def handle(self, *args, **kwargs):
        check_deadlines()
        self.stdout.write(self.style.SUCCESS('Проверка дедлайнов выполнена'))

