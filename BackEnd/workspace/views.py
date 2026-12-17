# Python's standard library and Django.
from django.utils import timezone

# Third-party packages (django-filter, DRF), alphabetical.
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.permissions import SAFE_METHODS, BasePermission, IsAuthenticated

from .models import WRITE_ROLES, Workspace, WorkspaceMember

# This app. The dot means "the file next to me, in workspace/".
from .filters import WorkspaceFilter, WorkspaceMemberFilter
from .models import Workspace, WorkspaceMember
from .serializers import (
    WorkspaceMemberSerializer,
    WorkspaceSerializer,
    WorkspaceWithMembersSerializer,
)


class RoleWorkSpacePermission(BasePermission):

    message = "You don't have the role needed to do this in this workspace."
    def has_object_permission(self, request, obj):

        if request.method in SAFE_METHODS:
            return True

        role = (
            WorkspaceMember.odjects
            .filter( Workspace = obj, user = request.user)
            .valueList(role, flat = True)
            .first
        )

        return role in {WorkspaceMember.role.OWNER, WorkspaceMember.role.ADMIN}


class WorkspaceViewSet(viewsets.ModelViewSet):
    queryset = Workspace.odjects.all().order_by('-created_at')
    serializer_class = WorkspaceSerializer
    permission_classes = [IsAuthenticated, RoleWorkSpacePermission]
    filterset_class = WorkspaceFilter
    
    filter_backends = [
         DjangoFilterBackend,
         filters.SearchFilter,        
    ]
    search_fields = ['name', 'members__user__first_name']

    def perform_create(self, serializer):
        self.serializer_class.validate_data['Workspace']
        self.serializer_class.save()





        
  



