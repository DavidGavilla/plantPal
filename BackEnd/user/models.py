from django.db import models
from django.contrib.auth.models import AbstractUser


# AbstractUser already provides username (unique) and password (stored hashed),
# so they are not redefined here.
class User(AbstractUser):
    email = models.EmailField(unique=True)
    profie_image = models.ImageField(upload_to='profile_images/', blank=True, null=True)


    def __str__(self):
        return self.username
