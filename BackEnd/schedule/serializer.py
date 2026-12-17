from rest_framework import serializers

from .models import Schedule, ScheduleTask


class ScheduleSerializer(serializers.ModelSerializer):
    """Create (POST) and read (GET) a schedule. `plant` is writable: you must send it on create."""

    class Meta:
        model = Schedule
        fields = ['id', 'plant', 'diagnosis', 'date_added']
        # FIX: 'plant' was here too. A read-only field never reaches validated_data,
        # so creating a schedule crashed with KeyError: 'plant'.
        read_only_fields = ['id', 'date_added']


class ScheduleUpdateSerializer(serializers.ModelSerializer):
    """
    FIX (update loophole): used only for PUT/PATCH.
    `plant` is read-only here, so a calendar can't be moved to another plant
    (possibly someone else's). If the client sends "plant", DRF ignores it.
    """

    class Meta:
        model = Schedule
        fields = ['id', 'plant', 'diagnosis', 'date_added']
        read_only_fields = ['id', 'plant', 'date_added']


class ScheduleTaskSerializer(serializers.ModelSerializer):
    """Create (POST) and read (GET) a task. `schedule` is writable: you must send it on create."""

    class Meta:
        model = ScheduleTask
        fields = ['id', 'schedule', 'title', 'description', 'task_type', 'date', 'is_completed', 'date_added']
        read_only_fields = ['id', 'date_added']


class ScheduleTaskUpdateSerializer(serializers.ModelSerializer):
    """
    FIX (update loophole): used only for PUT/PATCH.
    `schedule` is read-only here, so a task can't be moved into another
    calendar (possibly someone else's). PATCH {"is_completed": true} still works.
    """

    class Meta:
        model = ScheduleTask
        fields = ['id', 'schedule', 'title', 'description', 'task_type', 'date', 'is_completed', 'date_added']
        read_only_fields = ['id', 'schedule', 'date_added']


class ScheduleWithTasksSerializer(serializers.ModelSerializer):
    # 'tasks' is the related_name of ScheduleTask.schedule, so DRF finds them by that name.
    tasks = ScheduleTaskSerializer(many=True, read_only=True)

    class Meta:
        model = Schedule
        fields = ['id', 'plant', 'diagnosis', 'date_added', 'tasks']
        read_only_fields = ['id', 'date_added']
