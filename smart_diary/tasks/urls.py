from django.urls import path
from . import views 

urlpatterns = [
    # Auth
    path('api/auth/register/', views.RegisterView.as_view(), name='register'),
    path('api/auth/login/', views.CustomTokenObtainPairView.as_view(), name='login'),
    path('api/auth/refresh/', views.CustomTokenRefreshView.as_view(), name='token_refresh'),
    path('api/auth/logout/', views.LogoutView.as_view(), name='logout'),
    path('api/auth/me/', views.CurrentUserView.as_view(), name='current-user'),

    # Tasks 
    path('api/tasks/', views.TaskListCreateView.as_view(), name='task-list'),
    path('api/tasks/<int:pk>/', views.TaskDetailView.as_view(), name='task-detail'),

    # Projects
    path('api/projects/', views.ProjectListCreateView.as_view(), name='project-list'),
    path('api/projects/<int:pk>/', views.ProjectDetailView.as_view(), name='project-detail'),

    # Tags 
    path('api/tags/', views.TagListCreateView.as_view(), name='tag-list'),
    path('api/tags/<int:pk>/', views.TagDetailView.as_view(), name='tag-detail'),

    # Comments
    path('api/tasks/<int:task_id>/comments/', views.CommentListCreateView.as_view(), name='comment-list'),
    path('api/comments/<int:pk>/', views.CommentDetailView.as_view(), name='comment-detail'),

    # Notifications
    path('api/notifications/', views.NotificationListView.as_view(), name='notification-list'),
    path('api/notifications/<int:pk>/read/', views.NotificationMarkAsReadView.as_view(), name='notification-read'),

    path('api/stats/', views.UserStatsView.as_view(), name='user-stats'),
]