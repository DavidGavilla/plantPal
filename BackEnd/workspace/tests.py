"""
Workspace model tests. Run with: python manage.py test workspace

The access rules by role (viewer reads, member writes, admin deletes...) will
be tested when the views use the workspace mixin.
"""

from django.db import IntegrityError, transaction
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from plant.models import Plant
from user.models import User
from workspace.models import (
    DELETE_ROLES,
    WRITE_ROLES,
    Workspace,
    WorkspaceMember,
    create_personal_workspace,
)

PASSWORD = 'Plant-Pal-2026!'
Role = WorkspaceMember.Role


class RegisterCreatesWorkspaceTests(APITestCase):
    def test_register_gives_a_personal_workspace_as_owner(self):
        response = self.client.post(
            reverse('register'),
            {'email': 'ana@example.com', 'password': PASSWORD, 'first_name': 'Ana', 'last_name': 'Ruiz'},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        member = WorkspaceMember.objects.get(user__email='ana@example.com')
        self.assertEqual(member.role, Role.OWNER)
        self.assertEqual(member.workspace.name, 'Workspace de Ana')

    def test_failed_register_creates_no_workspace(self):
        self.client.post(reverse('register'), {'email': 'bad', 'password': PASSWORD}, format='json')

        self.assertFalse(Workspace.objects.exists())


class MeListsWorkspacesTests(APITestCase):
    def test_me_lists_my_workspaces_with_my_role(self):
        ana = User.objects.create_user(email='ana@example.com', password=PASSWORD)
        own = create_personal_workspace(ana)
        farm = Workspace.objects.create(name='Finca')
        WorkspaceMember.objects.create(workspace=farm, user=ana, role=Role.VIEWER)
        self.client.force_authenticate(ana)

        workspaces = self.client.get(reverse('me')).data['workspaces']

        self.assertEqual(
            workspaces,
            [
                {'id': str(own.id), 'name': own.name, 'role': Role.OWNER},
                {'id': str(farm.id), 'name': 'Finca', 'role': Role.VIEWER},
            ],
        )


class WorkspaceModelTests(APITestCase):
    def setUp(self):
        self.ana = User.objects.create_user(email='ana@example.com', password=PASSWORD)
        self.workspace = create_personal_workspace(self.ana)

    def test_a_user_is_only_once_in_a_workspace(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            WorkspaceMember.objects.create(workspace=self.workspace, user=self.ana, role=Role.VIEWER)

    def test_new_members_are_viewers_by_default(self):
        leo = User.objects.create_user(email='leo@example.com', password=PASSWORD)

        self.assertEqual(WorkspaceMember.objects.create(workspace=self.workspace, user=leo).role, Role.VIEWER)

    def test_a_plant_needs_a_workspace(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Plant.objects.create(name='Fern', scientific_name='Nephrolepis')

    def test_deleting_the_workspace_deletes_its_plants(self):
        Plant.objects.create(name='Fern', scientific_name='Nephrolepis', workspace=self.workspace)

        self.workspace.delete()

        self.assertFalse(Plant.objects.exists())

    def test_role_rules(self):
        self.assertEqual(WRITE_ROLES, {Role.OWNER, Role.ADMIN, Role.MEMBER})
        self.assertEqual(DELETE_ROLES, {Role.OWNER, Role.ADMIN})
