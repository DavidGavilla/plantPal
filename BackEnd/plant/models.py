import uuid

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q
from django.utils import timezone


class Plant(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    scientific_name = models.CharField(max_length=100)
    date_added = models.DateField(auto_now_add=True)
    # The workspace the plant belongs to. Access rights come from its members
    # (workspace.WorkspaceMember). Workspace deleted -> its plants are deleted too.
    workspace = models.ForeignKey('workspace.Workspace', on_delete=models.CASCADE, related_name='plants')
    # Informative only: who created it. It gives no access rights.
    # Creator deleted -> the plant stays (other members may still use it).
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_plants',
    )
    plant_photo = models.ImageField(upload_to='plant_profile_photos/', blank=True, null=True)
    # Where the plant is, for the weather API. Optional: a plant without a
    # location simply gets no weather data. 6 decimals is about 11 cm.
    latitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True,
        validators=[MinValueValidator(-90), MaxValueValidator(90)],
    )
    longitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True,
        validators=[MinValueValidator(-180), MaxValueValidator(180)],
    )

    class Meta:
        constraints = [
            # Both coordinates or none: half a location is useless.
            models.CheckConstraint(
                condition=Q(latitude__isnull=True, longitude__isnull=True)
                | Q(latitude__isnull=False, longitude__isnull=False),
                name='plant_location_both_or_none',
            ),
        ]

    def __str__(self):
        return self.name


class PlantPhoto(models.Model):

    class Source(models.TextChoices):
        CAMERA = 'camera', 'Camera'      # automatic photo from a device
        MANUAL = 'manual', 'Manual'      # the user asked the camera for a photo now (limited per plan)
        UPLOAD = 'upload', 'Upload'      # the user uploaded a file from their phone/PC

    class AnalysisStatus(models.TextChoices):
        PENDING = 'pending', 'Pending'          # waiting in the queue for the AI
        PROCESSING = 'processing', 'Processing'  # the AI is working on it
        DONE = 'done', 'Done'                    # a Diagnosis exists for it
        FAILED = 'failed', 'Failed'              # the AI API failed: can be retried

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    plant = models.ForeignKey(Plant, on_delete=models.CASCADE, related_name='photos')
    photo = models.ImageField(upload_to='plant_photos/')
    taken_at = models.DateTimeField(default=timezone.now)
    source = models.CharField(max_length=10, choices=Source.choices, default=Source.UPLOAD)
    analysis_status = models.CharField(
        max_length=12, choices=AnalysisStatus.choices, default=AnalysisStatus.PENDING,
    )
    # When the Device model exists, add:
    # device = models.ForeignKey('device.Device', on_delete=models.SET_NULL, null=True, blank=True, related_name='photos')

    def __str__(self):
        return f'{self.plant} @ {self.taken_at:%Y-%m-%d %H:%M}'
