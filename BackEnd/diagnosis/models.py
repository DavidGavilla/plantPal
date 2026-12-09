from django.db import models
import uuid
from plant.models import plants


class diagnosis(models.Model):

    class HealthStatus(models.TextChoices):
        HEALTHY = "healthy", "Healthy"                  # HealthProbability >= 0.80
        NEEDS_ATTENTION = "needs_attention", "Needs attention"  # 0.50 - 0.79
        UNHEALTHY = "unhealthy", "Unhealthy"            # < 0.50
        UNKNOWN = "unknown", "Unknown"                  # bad photo / not a plant

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    description = models.TextField()
    plant = models.ForeignKey(plants, on_delete=models.CASCADE, related_name='diagnosis')
    healthProbability = models.DecimalField(max_digits=5, decimal_places=4)  # 0.0000 - 1.0000
    healthStatus = models.CharField(
        max_length=20,
        choices=HealthStatus.choices,
        default=HealthStatus.UNKNOWN,
    )
    aiProvider = models.CharField(max_length=100, editable=False)
    rawAiResponse = models.JSONField(editable=False)            
    createdAt = models.DateTimeField(auto_now_add=True)         


class diagnosisProblem(models.Model):

    class Severity(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    diagnosis = models.ForeignKey(diagnosis, on_delete=models.CASCADE, related_name='diagnosisProblems')
    problemName = models.CharField(max_length=100)
    probability = models.DecimalField(max_digits=5, decimal_places=4)  
    description = models.TextField(blank=True)
    treatment = models.TextField(blank=True)
    prevention = models.TextField(blank=True)
    severity = models.CharField(
        max_length=10,
        choices=Severity.choices,
        default=Severity.LOW,
    )
