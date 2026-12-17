import uuid

from django.db import models

from diagnosis.models import Diagnosis
from plant.models import Plant


class Schedule(models.Model):
    """
    A plant's care calendar: tasks a PERSON does. It can come from an AI
    diagnosis or be made by hand.

    Automatic watering by a device does NOT go here: it will be handled by
    the irrigation rules/events models.

    When the Field model exists: add a nullable `field` FK, make `plant`
    nullable too, and add a CheckConstraint so exactly one of them is set.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    # Plant deleted -> its calendars are deleted too.
    plant = models.ForeignKey(Plant, on_delete=models.CASCADE, related_name='schedules')
    # Optional: a calendar can exist without a diagnosis.
    # Diagnosis deleted -> the calendar stays, only the link is emptied.
    diagnosis = models.ForeignKey(
        Diagnosis,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='schedules',
    )
    date_added = models.DateField(auto_now_add=True)


class ScheduleTask(models.Model):
    """One thing a person must do on one day, inside a calendar."""

    class TaskType(models.TextChoices):
        # A REMINDER to water by hand, for plants without an irrigation device.
        WATERING = 'watering', 'Watering'
        FERTILIZING = 'fertilizing', 'Fertilizing'
        PRUNING = 'pruning', 'Pruning'
        TREATMENT = 'treatment', 'Treatment'
        REPOTTING = 'repotting', 'Repotting'
        OTHER = 'other', 'Other'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    # Calendar deleted -> its tasks are deleted too.
    # related_name='tasks': the serializer (tasks = ...), the views
    # (prefetch_related('tasks'), tasks__date) and the tests use this name.
    schedule = models.ForeignKey(Schedule, on_delete=models.CASCADE, related_name='tasks')
    title = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    task_type = models.CharField(max_length=20, choices=TaskType.choices, default=TaskType.OTHER)
    date = models.DateField()  # the day the task must be done (set by the user or the AI)
    is_completed = models.BooleanField(default=False)
    date_added = models.DateField(auto_now_add=True)
