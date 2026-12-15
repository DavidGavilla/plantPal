from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import User


class RegisterSerializer(serializers.ModelSerializer):
    """Creates an account. The password is accepted but never returned."""

    # Declared by hand so it is write-only (the model's field holds the hash).
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})

    class Meta:
        model = User
        # Explicit list: never '__all__', or anyone could send is_staff/is_superuser.
        fields = ['id', 'email', 'first_name', 'last_name', 'phone_number', 'password']
        read_only_fields = ['id']

    def validate_email(self, value):
        # Save emails in lowercase so Ana@x.com and ana@x.com can't be two accounts.
        email = value.lower()
        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError('An account with this email already exists.')
        return email

    def validate_password(self, value):
        # Django's AUTH_PASSWORD_VALIDATORS: min length, too common, all numbers...
        validate_password(value)
        return value

    def create(self, validated_data):
        # create_user hashes the password. The default create() would store it as plain text.
        return User.objects.create_user(**validated_data)


class UserSerializer(serializers.ModelSerializer):
    """The logged-in user's profile: everything except the password."""

    class Meta:
        model = User
        fields = ['id', 'email', 'first_name', 'last_name', 'phone_number', 'profile_image', 'date_joined']
        # email is the login field: changing it needs its own endpoint that asks for the password.
        read_only_fields = ['id', 'email', 'date_joined']
