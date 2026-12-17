import uuid

from django.conf import settings
from django.db import models


class Workspace(models.Model):
    """
    A shared space: "My home", "Los Olivos farm"... Plants, fields and devices
    belong to a workspace, and users get access through WorkspaceMember.

    The paid plan will hang from here too (a Subscription per workspace), so
    plan limits (max plants, devices...) are counted per workspace.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    # Informative only. Creator deleted -> the workspace stays for the other members.
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_workspaces',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class WorkspaceMember(models.Model):
    """A user inside a workspace, with one role. A user can be in several workspaces."""

    class Role(models.TextChoices):
        OWNER = 'owner', 'Owner'      # everything, including billing and deleting the workspace
        ADMIN = 'admin', 'Admin'      # manages plants, fields, devices and members
        MEMBER = 'member', 'Member'   # uses and edits, but can't delete
        VIEWER = 'viewer', 'Viewer'   # read only

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name='members')
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='workspace_memberships',
    )
    # Default is the role with the fewest rights: higher roles are always given on purpose.
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.VIEWER)
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['workspace', 'user'], name='unique_member_per_workspace'),
        ]

    def __str__(self):
        return f'{self.user} in {self.workspace} ({self.role})'


# Which roles may do what. One place to change it, used by the access rules.
READ_ROLES = frozenset(WorkspaceMember.Role.values)
WRITE_ROLES = frozenset({WorkspaceMember.Role.OWNER, WorkspaceMember.Role.ADMIN, WorkspaceMember.Role.MEMBER})
DELETE_ROLES = frozenset({WorkspaceMember.Role.OWNER, WorkspaceMember.Role.ADMIN})


def create_personal_workspace(user) -> Workspace:
    """Every new user gets their own workspace, with themselves as owner.
    Call it inside transaction.atomic() together with the user creation."""
    workspace = Workspace.objects.create(name=f'Workspace de {user.first_name or user.email}', created_by=user)
    WorkspaceMember.objects.create(workspace=workspace, user=user, role=WorkspaceMember.Role.OWNER)
    return workspace
