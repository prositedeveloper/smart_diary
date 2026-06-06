from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinLengthValidator, RegexValidator, ValidationError
from django.utils import timezone
from datetime import date, timedelta

# Create your models here.
class User(AbstractUser):
    avatars = models.ImageField(upload_to='avatars/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    settings = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return self.username
    
    class Meta:
        db_table = 'users'


class Project(models.Model):
    name = models.CharField(
        max_length=100,
        validators=[MinLengthValidator(3, message="Название должно содержать минимум 3 символа")]
    )
    description = models.TextField(blank=True, null=True)
    color = models.CharField(
        max_length=7,
        default=808080,
        validators=[RegexValidator(
            regex='^([A-Fa-f0-9]{6})$',
            message='Цвет должен быть в формате HEX (RRGGBB)'
        )]
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='projects')

    def __str__(self):
        return self.name 
    
    class Meta:
        db_table = 'projects'
        unique_together = ['name', 'owner']
        indexes = [
            models.Index(fields=['owner']),
        ]

    
class Tag(models.Model):
    name = models.CharField(max_length=50)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tags')

    def __str__(self):
        return self.name 
    
    class Meta:
        db_table = 'tags'
        unique_together = ['name', 'owner']
        indexes = [
            models.Index(fields=['owner'])
        ]


class Task(models.Model):
    class Status(models.TextChoices):
        NEW = 'New', 'Новая'
        IN_PROGRESS = 'InProgress', 'В работе'
        COMPLETED = 'Completed', 'Выполнена'

    class Priority(models.TextChoices):
        LOW = 'Low', 'Низкий'
        MEDIUM = 'Medium', 'Средний'
        HIGH = 'High', 'Высокий'

    class Recurrence(models.TextChoices):
        NONE = 'None', 'Не повторяется'
        DAILY = 'Daily', 'Ежедневно'
        WEEKLY = 'Weekly', 'Еженедельно'
        MONTHLY = 'Monthly', 'Ежемесячно'
        YEARLY = 'Yearly', 'Ежегодно'

    title = models.CharField(
        max_length=200,
        validators=[MinLengthValidator(3, message="Заголовок должен содержать минимум 3 символа")]
    )
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deadline = models.DateTimeField(blank=True, null=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NEW
    )
    priority = models.CharField(
        max_length=20,
        choices=Priority.choices,
        default=Priority.MEDIUM
    )
    project = models.ForeignKey(
        Project,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='tasks'
    )
    recurrence = models.CharField(
        max_length=20,
        choices=Recurrence.choices,
        default=Recurrence.NONE,
        verbose_name='Повторение'
    )
    recurrence_end_date = models.DateField(
        null=True,
        blank=True,
        verbose_name='Дата окончания повтора'
    )
    recurrence_interval = models.PositiveIntegerField(
        default=1,
        verbose_name='Интервал повторения'
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tasks')
    tags = models.ManyToManyField(Tag, through='TaskTag', related_name='tasks')


    def clean(self):
        if self.deadline and self.deadline < timezone.now():
            raise ValidationError({'deadline': 'Дедлайн не может быть в прошлом'})
        if self.deadline and self.created_at and self.deadline < self.created_at:
            raise ValidationError({'deadline': 'Дедлайн не может быть раньше даты создания'})
        
    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title 
    
    class Meta:
        db_table = 'tasks'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['priority']),
            models.Index(fields=['deadline']),
            models.Index(fields=['user', 'status']),
            models.Index(fields=['user', 'priority']),
        ]


class TaskTag(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE)
    tag = models.ForeignKey(Tag, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'task_tags'
        unique_together = ['task', 'tag']


class Comment(models.Model):
    text = models.TextField(verbose_name='Текст комментария')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='Задача'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='comments',
        verbose_name='Пользователь'
    )

    def __str__(self):
        return f'Комментарий к {self.task.title} от {self.user.username}'
    
    class Meta:
        db_table = 'comments'
        ordering = ['-created_at']


class Notification(models.Model):
    class NotificationType(models.TextChoices):
        DEADLINE_SOON = 'DeadlineSoon', 'Скоро дедлайн'
        TASK_COMPLETED = 'TaskCompleted', 'Задача выполнена'
        TASK_ASSIGNED = 'TaskAssigned', 'Назначена задача'

    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name='Пользователь'
    )
    message = models.TextField(verbose_name='Сообщение')
    is_read = models.BooleanField(default=False, verbose_name='Прочитано')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    notification_type = models.CharField(
        max_length=20,
        choices=NotificationType.choices,
        default=NotificationType.DEADLINE_SOON,
        verbose_name='Тип уведомления'
    )
    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='notifications',
        verbose_name='Задача'
    )

    def __str__(self):
        return f'Уведомление для {self.user.username}: {self.message}'
    
    class Meta:
        db_table = 'notifications'
        ordering = ['-created_at']


def check_deadlines():
    now = timezone.now()
    tasks = Task.objects.filter(
        deadline__gte=now,
        deadline__lte=now + timedelta(days=1),
        status=Task.Status.NEW
    )
    for task in tasks:
        Notification.objects.create(
            user=task.user,
            message=f"Скоро дедлайн для задачи '${task.title}!'",
            notification_type=Notification.NotificationType.DEADLINE_SOON,
            task=task
        )
