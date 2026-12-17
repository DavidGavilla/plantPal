"""
Schedule views. Every view only sees the schedules of plants the logged-in
user is a member of (PlantAccessMixin, membership/access.py).
Any member can read; only the plant's owners can create, edit or delete.

Access chain (how each model reaches its plant):
    Schedule     -> plant               plant_path = 'plant'
    ScheduleTask -> schedule -> plant   plant_path = 'schedule__plant'

The mixin only protects the object in the URL. Any id the client sends in the
body (plant, diagnosis, schedule) must be checked by hand in perform_create /
perform_update (require_owner), or made read-only on update.
"""
from django.utils import timezone
from rest_framework import generics, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

# DISABLED: used the deleted membership mixin. Rewrite with workspace/access.py (see the TODO list).
# from membership.access import PlantAccessMixin, require_owner
from schedule.models import Schedule, ScheduleTask
from schedule.serializer import (
    ScheduleSerializer,
    ScheduleTaskSerializer,
    ScheduleTaskUpdateSerializer,
    ScheduleUpdateSerializer,
    ScheduleWithTasksSerializer,
)


def check_diagnosis_matches_plant(diag, plant) -> None:
    """A schedule may only link a diagnosis of one of ITS plant's photos."""
    if diag is not None and diag.photo.plant_id != plant.id:
        raise PermissionDenied("That diagnosis is not from this plant.")


# DISABLED: used the deleted membership mixin. Rewrite with workspace/access.py (see the TODO list).
# # =============================================================================
# # Schedules
# # =============================================================================
#
# class UserScheduleListCreateApiView(PlantAccessMixin, generics.ListCreateAPIView):
#     """
#     GET  /api/user_schedules/ -> schedules of my plants
#     POST /api/user_schedules/ -> create a schedule for a plant I own
#     """
#     queryset = Schedule.objects.select_related('plant')
#     serializer_class = ScheduleSerializer
#     plant_path = 'plant'
#
#     def perform_create(self, serializer):
#         # The membership filter only protects reads. On create, the client chooses
#         # the plant (and maybe a diagnosis) in the body, so check them.
#         plant = serializer.validated_data['plant']
#         require_owner(self.request.user, plant, "You can only create schedules for plants you own.")
#         check_diagnosis_matches_plant(serializer.validated_data.get('diagnosis'), plant)
#         serializer.save()
#
#
# class UserScheduleRetrieveUpdateDestroyAPIView(PlantAccessMixin, generics.RetrieveUpdateDestroyAPIView):
#     """
#     GET    /api/user_schedules/<id>/ -> one of my schedules
#     PUT    /api/user_schedules/<id>/ -> edit it (owners only, plant can't change)
#     PATCH  /api/user_schedules/<id>/ -> edit some fields (owners only, plant can't change)
#     DELETE /api/user_schedules/<id>/ -> delete it and its tasks (owners only)
#     """
#     queryset = Schedule.objects.select_related('plant')
#     plant_path = 'plant'
#     lookup_field = 'id'  # the URL uses <uuid:id> instead of the default <pk>
#
#     def get_serializer_class(self):
#         # Update loophole: on edit use the serializer where `plant` is
#         # read-only, so the schedule can't be moved to someone else's plant.
#         if self.request.method in ('PUT', 'PATCH'):
#             return ScheduleUpdateSerializer
#         return ScheduleSerializer
#
#     def perform_update(self, serializer):
#         # `diagnosis` can still change: check the new one is from THIS schedule's plant.
#         check_diagnosis_matches_plant(serializer.validated_data.get('diagnosis'), serializer.instance.plant)
#         serializer.save()
#
#
# class UserScheduleWithScheduleTaskListApiView(PlantAccessMixin, generics.ListAPIView):
#     queryset = Schedule.objects.select_related('plant', 'diagnosis').prefetch_related('tasks')
#     serializer_class = ScheduleWithTasksSerializer
#     plant_path = 'plant'
#
#
# class UserScheduleWithTasksDetailApiView(PlantAccessMixin, generics.RetrieveAPIView):
#     queryset = Schedule.objects.select_related('plant', 'diagnosis').prefetch_related('tasks')
#     serializer_class = ScheduleWithTasksSerializer
#     plant_path = 'plant'
#     lookup_field = 'id'
#
#
# # =============================================================================
# # Schedule tasks
# # =============================================================================
#
# class UserScheduleTaskListCreateApiView(PlantAccessMixin, generics.ListCreateAPIView):
#     """
#     GET  /api/user_schedule_tasks/ -> tasks of my schedules
#     POST /api/user_schedule_tasks/ -> add a task to a schedule of a plant I own
#     """
#     # 'schedule__plant': perform_create reads task_schedule.plant, load it in the same query.
#     queryset = ScheduleTask.objects.select_related('schedule__plant')
#     serializer_class = ScheduleTaskSerializer
#     plant_path = 'schedule__plant'
#
#     def perform_create(self, serializer):
#         # On create, the client chooses the schedule in the body, so check I own its plant.
#         task_schedule = serializer.validated_data['schedule']
#         require_owner(self.request.user, task_schedule.plant, "You can only add tasks to your own schedules.")
#         serializer.save()
#
#
# class UserScheduleTaskRetrieveUpdateDestroyAPIView(PlantAccessMixin, generics.RetrieveUpdateDestroyAPIView):
#     """
#     GET    /api/user_schedule_tasks/<id>/ -> one of my tasks
#     PATCH  /api/user_schedule_tasks/<id>/ -> e.g. {"is_completed": true} to mark it done (owners only)
#     PUT    /api/user_schedule_tasks/<id>/ -> edit it (owners only, schedule can't change)
#     DELETE /api/user_schedule_tasks/<id>/ -> delete it (owners only)
#     """
#     queryset = ScheduleTask.objects.select_related('schedule__plant')
#     plant_path = 'schedule__plant'
#     lookup_field = 'id'  # the URL uses <uuid:id> instead of the default <pk>
#
#     def get_serializer_class(self):
#         # Update loophole: on edit use the serializer where `schedule` is
#         # read-only, so the task can't be moved into someone else's calendar.
#         if self.request.method in ('PUT', 'PATCH'):
#             return ScheduleTaskUpdateSerializer
#         return ScheduleTaskSerializer
#
#
# # =============================================================================
# # ViewSets (work in progress)
# # =============================================================================
#
# class ScheduleViewSet(PlantAccessMixin, viewsets.ModelViewSet):
#     queryset = Schedule.objects.select_related('plant').order_by('-date_added')
#     plant_path = 'plant'   # reads: only schedules of my plants (the mixin filters)
#
#     # Edit: plant can't change
#     def get_serializer_class(self):
#         if self.action in ('update', 'partial_update'):
#             return ScheduleUpdateSerializer
#         return ScheduleSerializer
#
#     # Create: I must own the plant in the body, and the diagnosis must match it
#     def perform_create(self, serializer):
#         plant = serializer.validated_data['plant']
#         require_owner(self.request.user, plant, "You can only create schedules for plants you own.")
#         check_diagnosis_matches_plant(serializer.validated_data.get('diagnosis'), plant)
#         serializer.save()
#
#     # Edit: a new diagnosis must be from the schedule's plant
#     def perform_update(self, serializer):
#         check_diagnosis_matches_plant(serializer.validated_data.get('diagnosis'), serializer.instance.plant)
#         serializer.save()
#
#     @action(detail=False, methods=['get'])
#     def today(self, request):
#         qs = (
#             self.get_queryset()                          # YOUR version: only my schedules
#             .filter(tasks__date=timezone.localdate())    # with some task today
#             .prefetch_related('tasks__date')
#             .distinct()
#         )
#         serializer = ScheduleWithTasksSerializer(qs, many=True)
#         return Response(serializer.data)
#
#     @action(detail= False, methods='get')
#     def pending(self, request):
#         qs = (
#             self.get_queryset()
#             .filter(scheduleTask__is_completed = False)
#             .prefetch_related(task__is_complete)
#             .distinct()
#         )
#         serializer = ScheduleWithTasksSerializer(qs, many = True)
#         return serializer.data
#
#
# class ScheduleTaskViewSet(PlantAccessMixin, viewsets.ModelViewSet):
#     queryset = ScheduleTask.objects.select_related('schedule__plant').order_by('date')
#     plant_path = 'schedule__plant'   # reads: only tasks of my plants (the mixin filters)
#
#     def get_serializer_class(self):
#         if self.action in ('update', 'partial_update'):
#             return ScheduleTaskUpdateSerializer
#         return ScheduleTaskSerializer
#
#     # Create: I must own the plant of the schedule in the body
#     def perform_create(self, serializer):
#         task_schedule = serializer.validated_data['schedule']
#         require_owner(self.request.user, task_schedule.plant, "You can only add tasks to your own schedules.")
#         serializer.save()
