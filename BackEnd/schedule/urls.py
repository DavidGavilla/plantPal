from django.urls import path
from rest_framework import viewsets
from rest_framework.routers import DefaultRouter
from . import views

# Every path here is prefixed with /api/ (see BackEnd/urls.py).
# Pattern: one URL for the collection (list/create) and one with <uuid:id>
# for a single object (retrieve/update/delete).
urlpatterns = [
# DISABLED: used the deleted membership mixin. Rewrite with workspace/access.py (see the TODO list).
#     # ---- My data (logged-in user) ----
#     path('user_schedules/', views.UserScheduleListCreateApiView.as_view(), name='user_schedules'),
#     path('user_schedules/<uuid:id>/', views.UserScheduleRetrieveUpdateDestroyAPIView.as_view(), name='user_schedule_detail'),
#     # Read-only: a schedule with its tasks nested inside (GET only).
#     path('user_schedules_with_tasks/', views.UserScheduleWithScheduleTaskListApiView.as_view(), name='user_schedules_with_tasks'),
#     path('user_schedules_with_tasks/<uuid:id>/', views.UserScheduleWithTasksDetailApiView.as_view(), name='user_schedule_with_tasks_detail'),
#     path('user_schedule_tasks/', views.UserScheduleTaskListCreateApiView.as_view(), name='user_schedule_tasks'),
#     path('user_schedule_tasks/<uuid:id>/', views.UserScheduleTaskRetrieveUpdateDestroyAPIView.as_view(), name='user_schedule_task_detail'),
]

# DISABLED: used the deleted membership mixin. Rewrite with workspace/access.py (see the TODO list).
# router = DefaultRouter()
# router.register('schedule', views.ScheduleViewSet)
# urlpatterns += router.urls
