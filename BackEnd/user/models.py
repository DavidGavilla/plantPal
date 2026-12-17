import uuid
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models
# AbstractUser already provides username (unique) and password (stored hashed),
# so they are not redefined here.
class UserManager(BaseUserManager):
    """Creates users with email as the login field (there is no username)."""
    use_in_migrations = True

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('An email is required.')
        email = self.normalize_email(email)          # lower-cases the domain part
        user = self.model(email=email, **extra_fields)
        user.set_password(password)                  # stores the HASH, never the password
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        if extra_fields['is_staff'] is not True or extra_fields['is_superuser'] is not True:
            raise ValueError('A superuser must have is_staff=True and is_superuser=True.')
        return self.create_user(email, password, **extra_fields)


# 7-15 digits, optionally starting with + (e.g. +34600111222)
phone_validator = RegexValidator(
    regex=r'^\+?\d{7,15}$',
    message='Phone number must be 7 to 15 digits, optionally starting with +.',
)


def validate_timezone(value: str) -> None:
    """Accepts only real IANA time zone names, e.g. 'Europe/Madrid'."""
    try:
        ZoneInfo(value)
    except (ZoneInfoNotFoundError, ValueError):
        raise ValidationError(f'"{value}" is not a valid time zone (e.g. Europe/Madrid).')


class User(AbstractUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username = None                                   # removed: we log in with email
    email = models.EmailField(unique=True)            # unique: it is the login field
    first_name = models.CharField(max_length=150)     # required (optional in AbstractUser)
    last_name = models.CharField(max_length=150)      # required
    phone_number = models.CharField(max_length=16, blank=True, validators=[phone_validator])
    profile_image = models.ImageField(upload_to='profile_images/', blank=True)
    # Local time zone: "photo once a day" or "water only 6-9h" depend on it.
    # The frontend can send the browser's: Intl.DateTimeFormat().resolvedOptions().timeZone
    timezone = models.CharField(max_length=64, default='UTC', validators=[validate_timezone])
    # password is inherited from AbstractUser and always stores a hash

    USERNAME_FIELD = 'email'                          # what you log in with (admin, JWT...)
    REQUIRED_FIELDS = ['first_name', 'last_name']     # extra questions for createsuperuser

    objects = UserManager()

    def __str__(self):
        return self.email