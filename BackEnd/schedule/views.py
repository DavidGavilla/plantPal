"""
Schedule views. Every view only sees the logged-in user's rows (OwnedByUserMixin).

Ownership chain (who owns what):
    schedule     -> plant -> user               owner_field = 'plant__user'
    scheduleTask -> schedule -> plant -> user   owner_field = 'schedule__plant__user'

The mixin only protects the object in the URL. Any id the client sends in the
body (plant, diagnosis, schedule) must be checked by hand in perform_create /
perform_update, or made read-only on update.
"""
from django.utils import timezone

from django.shortcuts import get_object_or_404
from rest_framework import filters
from rest_framework import generics
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from core.mixins import OwnedByUserMixin
from schedule.models import schedule, scheduleTask
from schedule.serializer import (
    scheduleSerializer,
    scheduleTaskSerializer,
    scheduleTaskUpdateSerializer,
    scheduleUpdateSerializer,
    scheduleWithScheduleTaskSerializer,
)
from schedule.filter import scheduleFilter               # FIX: `filter` -> `schedule.filter` (ModuleNotFoundError)
from rest_framework.pagination import LimitOffsetPagination  # FIX: import the class, not the module
from rest_framework import viewsets
from rest_framework.response import Response            # FIX: was missing (used in user_schedules)
from django_filters.rest_framework import DjangoFilterBackend  # FIX: import the backend directly


# =============================================================================
# Schedules
# =============================================================================

class UserScheduleListCreateApiView(OwnedByUserMixin, generics.ListCreateAPIView):
    """
    GET  /api/user_schedules/ -> my schedules
    POST /api/user_schedules/ -> create a schedule for one of my plants
    """
    queryset = schedule.objects.select_related('plant')
    serializer_class = scheduleSerializer
    permission_classes = [IsAuthenticated]
    owner_field = 'plant__user'

    def perform_create(self, serializer):
        # The owner filter only protects reads. On create, the client chooses
        # the plant (and maybe a diagnosis) in the body, so check they are mine.
        plant = serializer.validated_data['plant']
        if plant.user != self.request.user:
            raise PermissionDenied("You can only create schedules for your own plants.")

        diag = serializer.validated_data.get('diagnosis')  # optional, may be missing
        if diag is not None and diag.plant != plant:
            raise PermissionDenied("That diagnosis is not from this plant.")

        # No user=... here: schedule has no user field, its owner is plant.user.
        serializer.save()


class UserScheduleRetrieveUpdateDestroyAPIView(OwnedByUserMixin, generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/user_schedules/<id>/ -> one of my schedules
    PUT    /api/user_schedules/<id>/ -> edit it (plant can't change)
    PATCH  /api/user_schedules/<id>/ -> edit some fields (plant can't change)
    DELETE /api/user_schedules/<id>/ -> delete it (and its tasks, CASCADE)
    """
    queryset = schedule.objects.select_related('plant')
    permission_classes = [IsAuthenticated]
    owner_field = 'plant__user'
    lookup_field = 'id'  # the URL uses <uuid:id> instead of the default <pk>

    def get_serializer_class(self):
        # FIX (update loophole): on edit use the serializer where `plant` is
        # read-only, so the schedule can't be moved to someone else's plant.
        if self.request.method in ('PUT', 'PATCH'):
            return scheduleUpdateSerializer
        return scheduleSerializer

    def perform_update(self, serializer):
        # FIX (update loophole): `diagnosis` can still change. Check the new one
        # is from THIS schedule's plant. serializer.instance.plant comes from the
        # object already found by get_object(), so it's already known to be mine.
        diag = serializer.validated_data.get('diagnosis')
        if diag is not None and diag.plant != serializer.instance.plant:
            raise PermissionDenied("That diagnosis is not from this plant.")
        serializer.save()


class UserScheduleWithScheduleTaskListApiView(OwnedByUserMixin, generics.ListAPIView):
    queryset = schedule.objects.select_related('plant', 'diagnosis').prefetch_related('tasks')
    serializer_class = scheduleWithScheduleTaskSerializer
    permission_classes = [IsAuthenticated]
    owner_field = 'plant__user'

class UserScheduleWithTasksDetailApiView(OwnedByUserMixin, generics.RetrieveAPIView):
    queryset = schedule.objects.select_related('plant', 'diagnosis').prefetch_related('tasks')
    serializer_class = scheduleWithScheduleTaskSerializer
    permission_classes = [IsAuthenticated]
    owner_field = 'plant__user'
    lookup_field = 'id'




# =============================================================================
# Schedule tasks
# =============================================================================

class UserScheduleTaskListCreateApiView(OwnedByUserMixin, generics.ListCreateAPIView):
    """
    GET  /api/user_schedule_tasks/ -> tasks of my schedules
    POST /api/user_schedule_tasks/ -> add a task to one of my schedules
    """
    # FIX: 'schedule__plant' instead of 'schedule'. perform_create reads
    # task_schedule.plant.user, so load the plant in the same query too.
    queryset = scheduleTask.objects.select_related('schedule__plant')
    serializer_class = scheduleTaskSerializer
    permission_classes = [IsAuthenticated]
    owner_field = 'schedule__plant__user'

    def perform_create(self, serializer):
        # The owner filter only protects reads. On create, the client chooses
        # the schedule in the body, so check that schedule is mine.
        # FIX: variable renamed from `schedule` to `task_schedule`: `schedule`
        # is also the model imported above, and the old name hid it.
        task_schedule = serializer.validated_data['schedule']
        if task_schedule.plant.user != self.request.user:
            # FIX: message was copied from the schedule view ("create schedules").
            raise PermissionDenied("You can only add tasks to your own schedules.")

        # FIX: removed the `diagnosis` check copied from the schedule view.
        # A task has no diagnosis field, so it was dead code (and compared a
        # plant with a schedule, which is never equal).

        serializer.save()


# FIX: class name typo, `Destro` -> `Destroy`.
class UserScheduleTaskRetrieveUpdateDestroyAPIView(OwnedByUserMixin, generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/user_schedule_tasks/<id>/ -> one of my tasks
    PATCH  /api/user_schedule_tasks/<id>/ -> e.g. {"is_completed": true} to mark it done
    PUT    /api/user_schedule_tasks/<id>/ -> edit it (schedule can't change)
    DELETE /api/user_schedule_tasks/<id>/ -> delete it
    """
    # FIX: added select_related, the owner filter goes through schedule -> plant.
    queryset = scheduleTask.objects.select_related('schedule__plant')
    permission_classes = [IsAuthenticated]
    owner_field = 'schedule__plant__user'
    lookup_field = 'id'  # the URL uses <uuid:id> instead of the default <pk>

    def get_serializer_class(self):
        # FIX (update loophole): on edit use the serializer where `schedule` is
        # read-only, so the task can't be moved into someone else's calendar.
        if self.request.method in ('PUT', 'PATCH'):
            return scheduleTaskUpdateSerializer
        return scheduleTaskSerializer

class ScheduleViewSet(viewsets.ModelViewSet):
    queryset = schedule.objects.select_related('plant').order_by('-date_added')   # + order
    ...  # (your current attributes)

    # ① Reads: every action only sees MY schedules
    def get_queryset(self):
        return super().get_queryset().filter(plant__user=self.request.user)

    # ② Edit: plant can't change
    def get_serializer_class(self):
        if self.action in ('update', 'partial_update'):
            return scheduleUpdateSerializer
        return scheduleSerializer

    # ③ Create: the plant (and diagnosis) in the body must be mine and match
    def perform_create(self, serializer):
        plant = serializer.validated_data['plant']
        if plant.user != self.request.user:
            raise PermissionDenied("You can only create schedules for your own plants.")
        diag = serializer.validated_data.get('diagnosis')
        if diag is not None and diag.plant != plant:
            raise PermissionDenied("That diagnosis is not from this plant.")
        serializer.save()

    # ④ Edit: a new diagnosis must be from the schedule's plant
    def perform_update(self, serializer):
        diag = serializer.validated_data.get('diagnosis')
        if diag is not None and diag.plant != serializer.instance.plant:
            raise PermissionDenied("That diagnosis is not from this plant.")
        serializer.save()

    @action(detail=False, methods=['get'])
    def today(self, request):
        qs = (
            self.get_queryset()                          # YOUR version: only my schedules
            .filter(tasks__date=timezone.localdate())    # with some task today
            .prefetch_related('tasks__date')
            .distinct()
        )
        serializer = scheduleWithScheduleTaskSerializer(qs, many=True)
        return Response(serializer.data)

    @action(detail= False, methods='get')
    def pending(self, request):
        qs = (
            self.get_queryset()
            .filter(scheduleTask__is_completed = False)
            .prefetch_related(task__is_complete)
            .distinct()
        )
        serializer = scheduleWithScheduleTaskSerializer(qs, many = True)
        return serializer.data

class scheduleTaskViewSet(viewsets.ModelViewSet):
    # FIX: `scheduleTask` (tasks), not `schedule`; `orderby` -> `order_by`.
    queryset = scheduleTask.objects.select_related('schedule__plant').order_by('date')


    def get_serializer_class(self):
        # FIX: the TASK serializers, not the schedule ones (those would read and
        # create schedules instead of tasks).
        if self.action in ('update', 'partial_update'):
            return scheduleTaskUpdateSerializer
        return scheduleTaskSerializer

    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return super().get_queryset().filter(schedule__plant__user = self.request.user)


  
