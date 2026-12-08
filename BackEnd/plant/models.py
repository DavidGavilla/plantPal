from django.db import models
import uuid

class plants(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    cientific_name = models.CharField(max_length=100)
    Date_added = models.DateField(auto_now_add=True)
    user = models.ForeignKey('user.User', on_delete=models.CASCADE, related_name='plants')
    plant_photo = models.ImageField(upload_to='plant_profile_photos/', blank=True, null=True)


class plantPhoto(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    plant = models.ForeignKey(plants, on_delete=models.CASCADE, related_name='photos')
    photo = models.ImageField(upload_to='plant_photos/')

