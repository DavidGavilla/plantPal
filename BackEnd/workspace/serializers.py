from rest_framework import serializers

from .models import Workspace, WorkspaceMember


class WorkspaceSerializer(serializers.ModelSerializer):
    """A workspace, without its members. Used to create, rename and list."""

    class Meta:
        model = Workspace
        fields = ['id', 'name', 'created_by', 'created_at']
        # created_by is set by the view from the logged-in user, never from the body.
        read_only_fields = ['id', 'created_by', 'created_at']


class WorkspaceMemberSerializer(serializers.ModelSerializer):
    """One user inside one workspace, with their role."""

    class Meta:
        model = WorkspaceMember
        fields = ['id', 'workspace', 'user', 'role', 'joined_at']
        read_only_fields = ['id', 'joined_at']


class WorkspaceWithMembersSerializer(serializers.ModelSerializer):
    """A workspace with its members nested inside. Read only."""

    # 'members' is the related_name of WorkspaceMember.workspace, so DRF finds them by that name.
    members = WorkspaceMemberSerializer(many=True, read_only=True)

    class Meta:
        model = Workspace
        fields = ['id', 'name', 'created_by', 'created_at', 'members']
        read_only_fields = ['id', 'created_by', 'created_at']
