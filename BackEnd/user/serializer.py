from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers

from workspace.models import create_personal_workspace

from .models import User


class RegisterSerializer(serializers.ModelSerializer):
    """Creates an account. The password is accepted but never returned."""

    # Declared by hand so it is write-only (the model's field holds the hash).
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})

    class Meta:
        model = User
        # Explicit list: never '__all__', or anyone could send is_staff/is_superuser.
        fields = ['id', 'email', 'first_name', 'last_name', 'phone_number', 'timezone', 'password']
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
        # atomic: the user and their personal workspace are saved together or
        # not at all. A user without a workspace could not create any plant.
        with transaction.atomic():
            # create_user hashes the password. The default create() would store it as plain text.
            user = User.objects.create_user(**validated_data)
            create_personal_workspace(user)
        return user


class UserSerializer(serializers.ModelSerializer):
    """The logged-in user's profile: everything except the password."""

    # Read only. The frontend needs a workspace id to create plants, and there
    # are no workspace endpoints yet, so /me/ lists them.
    workspaces = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'email', 'first_name', 'last_name', 'phone_number', 'profile_image',
            'timezone', 'date_joined', 'workspaces',
        ]
        # email is the login field: changing it needs its own endpoint that asks for the password.
        read_only_fields = ['id', 'email', 'date_joined']

    def get_workspaces(self, user: User) -> list[dict]:
        memberships = user.workspace_memberships.select_related('workspace').order_by('joined_at')
        return [
            {'id': str(m.workspace.id), 'name': m.workspace.name, 'role': m.role}
            for m in memberships
        ]
