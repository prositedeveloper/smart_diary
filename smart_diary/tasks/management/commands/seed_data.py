from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password
from django.utils import timezone 
from tasks.models import User, Project, Tag, Task, TaskTag, Comment, Notification
from django.db import transaction

class Command(BaseCommand):
    help = 'Заполняет базу данных тестовыми данными'

    def handle(self, *args, **kwargs):
        if User.objects.filter(username='testuser').exists():
            self.stdout.write(self.style.WARNING('Данные уже существуют...'))
            return 
        
        try:
            with transaction.atomic():  
                self.stdout.write(self.style.SUCCESS('Создание тестовых данных...'))

                user = User.objects.create(
                    username='testuser',
                    email='test@example.com',
                    password=make_password('testpass123'),
                    settings={'theme': 'dark', 'notifications': True}
                )
                self.stdout.write(f'Создан пользователь: {user.username}')

                projects = []
                project_data = [
                    ('Личные дела', 'Личные задачи и планы', 'FF5733'),
                    ('Работа', 'Рабочие проекты', '33FF57'),
                    ('Учеба', 'Курсы и обучение', '3357FF'),
                ]
                for name, desc, color in project_data:
                    project = Project.objects.create(
                        name=name,
                        description=desc,
                        color=color,
                        owner=user
                    )
                    projects.append(project)
                    self.stdout.write(f'Создан проект: {project.name}')

                tags = []
                tag_names = ['Важное', 'Срочное', 'Идея', 'Личное', 'Рабочее']
                for tag_name in tag_names:
                    tag = Tag.objects.create(name=tag_name, owner=user)
                    tags.append(tag)
                    self.stdout.write(f'Создан тег: {tag.name}')

                tasks_data = [
                    {
                        'title': 'Купить продукты',
                        'description': 'Молоко, хлеб, яйца, сыр',
                        'status': Task.Status.NEW,
                        'priority': Task.Priority.MEDIUM,
                        'project': projects[0],
                        'deadline': timezone.now() + timezone.timedelta(days=1),
                        'tags': [tags[1], tags[3]]  # Срочное, Личное
                    },
                    {
                        'title': 'Сдать отчет',
                        'description': 'Подготовить квартальный отчет для начальника',
                        'status': Task.Status.IN_PROGRESS,
                        'priority': Task.Priority.HIGH,
                        'project': projects[1],
                        'deadline': timezone.now() + timezone.timedelta(hours=5),
                        'tags': [tags[0], tags[1], tags[4]]  
                    },
                    {
                        'title': 'Прочитать книгу',
                        'description': 'Глава 3 "Изучаем Python"',
                        'status': Task.Status.NEW,
                        'priority': Task.Priority.LOW,
                        'project': projects[2],
                        'deadline': None,  
                        'tags': [tags[2], tags[3]]  
                    },
                    {
                        'title': 'Позвонить маме',
                        'description': '',
                        'status': Task.Status.NEW,
                        'priority': Task.Priority.MEDIUM,
                        'project': None, 
                        'deadline': timezone.now() + timezone.timedelta(days=2),
                        'tags': [tags[3]] 
                    },
                ]

                created_tasks = []
                for task_data in tasks_data:
                    tags_list = task_data.pop('tags')
                    task = Task.objects.create(user=user, **task_data)
                    task.tags.set(tags_list)
                    created_tasks.append(task)
                    self.stdout.write(f'Создана задача: {task.title}')

                comments_data = [
                    {'text': 'Надо купить еще кофе', 'task_title': tasks_data[0]['title']},
                    {'text': 'Отчет почти готов', 'task_title': tasks_data[1]['title']},
                ]

                for comment_data in comments_data:
                    task = Task.objects.get(title=comment_data['task_title'])
                    Comment.objects.create(
                        text=comment_data['text'],
                        user=user,
                        task=task
                    )
                    self.stdout.write(f'Создан комментарий к задаче: {task.title}')

                first_task = created_tasks[0] if created_tasks else None
                if first_task:
                    Notification.objects.create(
                        user=user,
                        message=f"Скоро дедлайн для задачи '{first_task.title}'!",
                        notification_type=Notification.NotificationType.DEADLINE_SOON,
                        task=first_task
                    )
                    self.stdout.write('Создано уведомление о дедлайне')

                self.stdout.write(self.style.SUCCESS(
                    f'Успешно создано: {User.objects.count()} пользователь, '
                    f'{Project.objects.count()} проектов, '
                    f'{Tag.objects.count()} тегов, '
                    f'{Task.objects.count()} задач, '
                    f'{Comment.objects.count()} комментариев, '
                    f'{Notification.objects.count()} уведомлений'
                ))
                
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Ошибка при создании данных: {e}'))
            import traceback
            self.stdout.write(self.style.ERROR(traceback.format_exc()))