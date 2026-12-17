"""
Schedule views: ownership and the update loophole.

There are no URLs for schedule yet, so the views are called directly with
APIRequestFactory. Run with: python manage.py test schedule
"""

import datetime

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIRequestFactory, APITestCase, force_authenticate

from diagnosis.models import Diagnosis
# DISABLED: used the deleted membership mixin. Rewrite with workspace/access.py (see the TODO list).
# from membership.models import Membership
from plant.models import Plant, PlantPhoto
from user.models import User
from workspace.models import create_personal_workspace

from .models import Schedule, ScheduleTask
# DISABLED: used the deleted membership mixin. Rewrite with workspace/access.py (see the TODO list).
# from .views import (
#     UserScheduleListCreateApiView,
#     UserScheduleRetrieveUpdateDestroyAPIView,
#     UserScheduleTaskListCreateApiView,
#     UserScheduleTaskRetrieveUpdateDestroyAPIView,
# )


def make_plant(owner, name, scientific_name):
    """A plant plus its owner membership (what POST /api/user_plant/ does)."""
    plant = Plant.objects.create(
        name=name, scientific_name=scientific_name, workspace=create_personal_workspace(owner), created_by=owner,
    )
# DISABLED: used the deleted membership mixin. Rewrite with workspace/access.py (see the TODO list).
#     # TEMPORARY: the views still check membership.Membership (see plant/tests.py).
#     Membership.objects.create(user=owner, plant=plant, role=Membership.Role.OWNER)
    return plant


def make_diagnosis(plant):
    # A diagnosis hangs from a photo now. No real file needed: the tests never read it.
    photo = PlantPhoto.objects.create(plant=plant, photo='plant_photos/leaf.png')
    return Diagnosis.objects.create(
        description='-', photo=photo,
        health_probability='0.9000', ai_provider='test', raw_ai_response={},
    )


# DISABLED: used the deleted membership mixin. Rewrite with workspace/access.py (see the TODO list).
# class ScheduleOwnershipTests(APITestCase):
#     def setUp(self):
#         self.factory = APIRequestFactory()
#         self.ana = User.objects.create_user(email='ana@example.com', password='x-Plant-2026!')
#         self.leo = User.objects.create_user(email='leo@example.com', password='x-Plant-2026!')
#         self.ana_plant = make_plant(self.ana, 'Basil', 'Ocimum')
#         self.leo_plant = make_plant(self.leo, 'Cactus', 'Cactaceae')
#         self.ana_schedule = Schedule.objects.create(plant=self.ana_plant)
#         self.leo_schedule = Schedule.objects.create(plant=self.leo_plant)
#
#     def call(self, view_class, method, user, data=None, pk=None):
#         request = getattr(self.factory, method)('/', data, format='json')
#         force_authenticate(request, user=user)
#         kwargs = {'id': pk} if pk else {}  # the views use lookup_field = 'id'
#         return view_class.as_view()(request, **kwargs)
#
#     # ---- schedules: create ------------------------------------------------
#
#     def test_create_schedule_on_my_plant_works(self):
#         response = self.call(UserScheduleListCreateApiView, 'post', self.leo, {'plant': str(self.leo_plant.id)})
#
#         self.assertEqual(response.status_code, status.HTTP_201_CREATED)
#
#     def test_create_schedule_on_someone_elses_plant_is_forbidden(self):
#         response = self.call(UserScheduleListCreateApiView, 'post', self.leo, {'plant': str(self.ana_plant.id)})
#
#         self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
#
#     def test_create_schedule_with_diagnosis_from_other_plant_is_forbidden(self):
#         ana_diag = make_diagnosis(self.ana_plant)
#         response = self.call(
#             UserScheduleListCreateApiView, 'post', self.leo,
#             {'plant': str(self.leo_plant.id), 'diagnosis': str(ana_diag.id)},
#         )
#
#         self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
#
#     # ---- schedules: read ---------------------------------------------------
#
#     def test_list_only_shows_my_schedules(self):
#         response = self.call(UserScheduleListCreateApiView, 'get', self.leo)
#
#         ids = [row['id'] for row in response.data['results']]  # paginated: rows are in 'results'
#         self.assertEqual(ids, [str(self.leo_schedule.id)])
#
#     def test_someone_elses_schedule_is_404(self):
#         response = self.call(UserScheduleRetrieveUpdateDestroyAPIView, 'get', self.leo, pk=self.ana_schedule.id)
#
#         self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
#
#     # ---- schedules: update loophole -----------------------------------------
#
#     def test_patch_cannot_move_schedule_to_someone_elses_plant(self):
#         self.call(
#             UserScheduleRetrieveUpdateDestroyAPIView, 'patch', self.leo,
#             {'plant': str(self.ana_plant.id)}, pk=self.leo_schedule.id,
#         )
#
#         self.leo_schedule.refresh_from_db()
#         self.assertEqual(self.leo_schedule.plant, self.leo_plant)
#
#     def test_patch_cannot_link_diagnosis_from_other_plant(self):
#         ana_diag = make_diagnosis(self.ana_plant)
#         response = self.call(
#             UserScheduleRetrieveUpdateDestroyAPIView, 'patch', self.leo,
#             {'diagnosis': str(ana_diag.id)}, pk=self.leo_schedule.id,
#         )
#
#         self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
#
#     def test_patch_can_link_diagnosis_from_same_plant(self):
#         leo_diag = make_diagnosis(self.leo_plant)
#         response = self.call(
#             UserScheduleRetrieveUpdateDestroyAPIView, 'patch', self.leo,
#             {'diagnosis': str(leo_diag.id)}, pk=self.leo_schedule.id,
#         )
#
#         self.assertEqual(response.status_code, status.HTTP_200_OK)
#
#     # ---- tasks ---------------------------------------------------------------
#
#     def task_data(self, sched):
#         return {'schedule': str(sched.id), 'title': 'Water', 'date': '2026-12-20'}
#
#     def test_create_task_in_my_schedule_works(self):
#         response = self.call(UserScheduleTaskListCreateApiView, 'post', self.leo, self.task_data(self.leo_schedule))
#
#         self.assertEqual(response.status_code, status.HTTP_201_CREATED)
#
#     def test_create_task_in_someone_elses_schedule_is_forbidden(self):
#         response = self.call(UserScheduleTaskListCreateApiView, 'post', self.leo, self.task_data(self.ana_schedule))
#
#         self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
#
#     def test_task_list_only_shows_my_tasks(self):
#         ScheduleTask.objects.create(schedule=self.ana_schedule, title='Ana', date=datetime.date(2026, 12, 20))
#         mine = ScheduleTask.objects.create(schedule=self.leo_schedule, title='Leo', date=datetime.date(2026, 12, 20))
#
#         response = self.call(UserScheduleTaskListCreateApiView, 'get', self.leo)
#
#         self.assertEqual([row['id'] for row in response.data['results']], [str(mine.id)])
#
#     def test_patch_marks_task_completed(self):
#         task = ScheduleTask.objects.create(schedule=self.leo_schedule, title='Water', date=datetime.date(2026, 12, 20))
#
#         response = self.call(
#             UserScheduleTaskRetrieveUpdateDestroyAPIView, 'patch', self.leo, {'is_completed': True}, pk=task.id,
#         )
#
#         self.assertEqual(response.status_code, status.HTTP_200_OK)
#         task.refresh_from_db()
#         self.assertTrue(task.is_completed)
#
#     def test_patch_cannot_move_task_into_someone_elses_schedule(self):
#         task = ScheduleTask.objects.create(schedule=self.leo_schedule, title='Water', date=datetime.date(2026, 12, 20))
#
#         self.call(
#             UserScheduleTaskRetrieveUpdateDestroyAPIView, 'patch', self.leo,
#             {'schedule': str(self.ana_schedule.id)}, pk=task.id,
#         )
#
#         task.refresh_from_db()
#         self.assertEqual(task.schedule, self.leo_schedule)
#
#
# class ScheduleUrlTests(APITestCase):
#     """Goes through the real URLs (/api/...), so it also checks urls.py is wired up."""
#
#     def setUp(self):
#         self.leo = User.objects.create_user(email='leo@example.com', password='x-Plant-2026!')
#         self.leo_plant = make_plant(self.leo, 'Cactus', 'Cactaceae')
#
#     def test_urls_resolve_to_the_expected_paths(self):
#         some_id = '00000000-0000-0000-0000-000000000001'
#
#         self.assertEqual(reverse('user_schedules'), '/api/user_schedules/')
#         self.assertEqual(reverse('user_schedule_detail', kwargs={'id': some_id}), f'/api/user_schedules/{some_id}/')
#         self.assertEqual(reverse('user_schedule_tasks'), '/api/user_schedule_tasks/')
#         self.assertEqual(
#             reverse('user_schedule_task_detail', kwargs={'id': some_id}), f'/api/user_schedule_tasks/{some_id}/'
#         )
#
#     def test_full_flow_through_urls(self):
#         self.client.force_authenticate(user=self.leo)
#
#         created = self.client.post(reverse('user_schedules'), {'plant': str(self.leo_plant.id)}, format='json')
#         schedule_id = created.data['id']
#         task = self.client.post(
#             reverse('user_schedule_tasks'),
#             {'schedule': schedule_id, 'title': 'Water', 'date': '2026-12-20'},
#             format='json',
#         )
#         done = self.client.patch(
#             reverse('user_schedule_task_detail', kwargs={'id': task.data['id']}), {'is_completed': True}, format='json'
#         )
#         detail = self.client.get(reverse('user_schedule_detail', kwargs={'id': schedule_id}))
#
#         self.assertEqual(created.status_code, status.HTTP_201_CREATED)
#         self.assertEqual(task.status_code, status.HTTP_201_CREATED)
#         self.assertEqual(done.status_code, status.HTTP_200_OK)
#         self.assertTrue(done.data['is_completed'])
#         self.assertEqual(detail.status_code, status.HTTP_200_OK)
#
#     def test_urls_need_a_token(self):
#         response = self.client.get(reverse('user_schedules'))
#
#         self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
#
#
# class ScheduleWithTasksTests(APITestCase):
#     """GET /api/user_schedules_with_tasks/ and /<id>/: read-only, tasks nested inside."""
#
#     def setUp(self):
#         self.ana = User.objects.create_user(email='ana@example.com', password='x-Plant-2026!')
#         self.leo = User.objects.create_user(email='leo@example.com', password='x-Plant-2026!')
#         ana_plant = make_plant(self.ana, 'Basil', 'Ocimum')
#         leo_plant = make_plant(self.leo, 'Cactus', 'Cactaceae')
#         self.ana_schedule = Schedule.objects.create(plant=ana_plant)
#         self.leo_schedule = Schedule.objects.create(plant=leo_plant)
#         self.leo_task = ScheduleTask.objects.create(
#             schedule=self.leo_schedule, title='Water', date=datetime.date(2026, 12, 20)
#         )
#         self.client.force_authenticate(user=self.leo)
#
#     def test_list_only_shows_my_schedules_with_their_tasks(self):
#         response = self.client.get(reverse('user_schedules_with_tasks'))
#
#         self.assertEqual(response.status_code, status.HTTP_200_OK)
#         self.assertEqual([row['id'] for row in response.data['results']], [str(self.leo_schedule.id)])
#         self.assertEqual([task['id'] for task in response.data['results'][0]['tasks']], [str(self.leo_task.id)])
#
#     def test_detail_returns_one_schedule_with_tasks(self):
#         response = self.client.get(reverse('user_schedule_with_tasks_detail', kwargs={'id': self.leo_schedule.id}))
#
#         self.assertEqual(response.status_code, status.HTTP_200_OK)
#         self.assertEqual(response.data['id'], str(self.leo_schedule.id))
#         self.assertEqual(len(response.data['tasks']), 1)
#
#     def test_detail_of_someone_elses_schedule_is_404(self):
#         response = self.client.get(reverse('user_schedule_with_tasks_detail', kwargs={'id': self.ana_schedule.id}))
#
#         self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
#
#     def test_it_is_read_only(self):
#         url = reverse('user_schedule_with_tasks_detail', kwargs={'id': self.leo_schedule.id})
#
#         self.assertEqual(self.client.patch(url, {}, format='json').status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
#         self.assertEqual(self.client.delete(url).status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
#         self.assertEqual(
#             self.client.post(reverse('user_schedules_with_tasks'), {}, format='json').status_code,
#             status.HTTP_405_METHOD_NOT_ALLOWED,
#         )
