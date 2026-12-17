import uuid

from django.db import models

from plant.models import PlantPhoto


class Diagnosis(models.Model):
    """What the AI said about ONE photo. Its plant is photo.plant."""

    class HealthStatus(models.TextChoices):
        HEALTHY = "healthy", "Healthy"                  # health_probability >= 0.80
        NEEDS_ATTENTION = "needs_attention", "Needs attention"  # 0.50 - 0.79
        UNHEALTHY = "unhealthy", "Unhealthy"            # < 0.50
        UNKNOWN = "unknown", "Unknown"                  # bad photo / not a plant

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    # The photo the AI analysed. Photo deleted -> its diagnoses are deleted too.
    photo = models.ForeignKey(PlantPhoto, on_delete=models.CASCADE, related_name='diagnoses')
    description = models.TextField()   # the AI's summary
    health_probability = models.DecimalField(max_digits=5, decimal_places=4)  # 0.0000 - 1.0000
    health_status = models.CharField(
        max_length=20,
        choices=HealthStatus.choices,
        default=HealthStatus.UNKNOWN,
    )
    ai_provider = models.CharField(max_length=100, editable=False)
    raw_ai_response = models.JSONField(editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'diagnoses'

    def __str__(self):
        return f'{self.photo.plant} - {self.health_status}'


class DiagnosisProblem(models.Model):

    class Severity(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    diagnosis = models.ForeignKey(Diagnosis, on_delete=models.CASCADE, related_name='problems')
    problem_name = models.CharField(max_length=100)
    probability = models.DecimalField(max_digits=5, decimal_places=4)
    description = models.TextField(blank=True)
    treatment = models.TextField(blank=True)
    prevention = models.TextField(blank=True)
    severity = models.CharField(
        max_length=10,
        choices=Severity.choices,
        default=Severity.LOW,
    )

    def __str__(self):
        return self.problem_name
