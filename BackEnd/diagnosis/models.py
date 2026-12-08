from django.db import models
import uuid
from plant.models import plants


class diagnosis(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    description = models.TextField()
    plant = models.ForeignKey(plants, on_delete=models.CASCADE, related_name='diagnosis')
