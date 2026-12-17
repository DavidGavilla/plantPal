from django_filters import FilterSet
from .models import Workspace, WorkspaceMember


class WorkspaceFilter(FilterSet):
    class Meta:
        model = Workspace
        fields = {
            'name' : ['iexact', 'icontains'],
            'members__user__first_name' : ['iexact', 'icontains'],
            'created_at' : ['gt', 'lt'],
        }


class WorkspaceMemberFilter(FilterSet):
    class Meta:
        model = WorkspaceMember
        fields = {
            'role' : ['exact'],
            'workspace__name' : ['iexact', 'icontains'],
            'joined_at' : ['gt', 'lt'],
        }
