from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.utils import timezone
from .models import Task, Project, Tag, Comment, Notification

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User 
        fields = ('id', 'username', 'email', 'avatars', 'created_at', 'settings')
        read_only_fields = ('id', 'created_at')

    
class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True)

    class Meta:
        model = User 
        fields = ('username', 'email', 'password', 'password2')
        extra_kwargs = {
            'password': {'write_only': True}
        }

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({'password': 'Пароли не совпадают'})
        return attrs 
    
    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(**validated_data)
        return user

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['username'] = user.username
        token['email'] = user.email 
        return token
    
class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag 
        fields = ('id', 'name')
        read_only_fields = ('id',)

class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project 
        fields = ('id', 'name', 'description', 'color', 'created_at')
        read_only_fields = ('id', 'created_at')

class TaskSerializer(serializers.ModelSerializer):
    project = ProjectSerializer(read_only=True)
    project_id = serializers.PrimaryKeyRelatedField(
        queryset=Project.objects.all(),
        source='project',
        write_only=True,
        required=False,
        allow_null=True
    )    
    tags = TagSerializer(many=True, read_only=True)
    tag_ids = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(),
        source='tags',
        write_only=True,
        many=True,
        required=False
    )
    user = UserSerializer(read_only=True)
    is_overdue = serializers.SerializerMethodField()
    days_until_deadline = serializers.SerializerMethodField()

    # Определяет просрочена ли задача
    def get_is_overdue(self, obj):
        if obj.deadline:
            return obj.deadline < timezone.now()
        return False 
    
    # Показывает, сколько дней осталось до дедлайна
    def get_days_until_deadline(self, obj):
        if obj.deadline:
            delta = obj.deadline - timezone.now()
            return delta.days 
        return None 

    class Meta:
        model = Task 
        fields = (
            'id', 'title', 'description', 'created_at', 'deadline',
            'status', 'priority', 'project', 'project_id', 'tags', 'tag_ids', 'user', 'recurrence', 
            'is_overdue', 'days_until_deadline'
        )
        read_only_fields = ('id', 'created_at', 'user', 'is_overdue', 'days_until_deadline')

class CommentSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = ('id', 'text', 'created_at', 'updated_at', 'task', 'user')
        read_only_fields = ('id', 'created_at', 'updated_at', 'user', 'task')

class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ('id', 'message', 'is_read', 'created_at', 'notification_type', 'task')
        read_only_fields = ('id', 'created_at', 'user', 'task')


class UserStatsSerializer(serializers.Serializer):
    total_tasks = serializers.IntegerField()
    completed_tasks = serializers.IntegerField()
    overdue_tasks = serializers.IntegerField()
    tasks_by_priority = serializers.DictField()
    tasks_by_status = serializers.DictField()

