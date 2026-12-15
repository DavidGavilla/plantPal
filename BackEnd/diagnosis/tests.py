from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from diagnosis.models import diagnosis, diagnosisProblem
from plant.models import plants


def make_user(username, **extra):
    return get_user_model().objects.create_user(
        username=username, email=f'{username}@example.com', password='pass12345', **extra
    )


def make_diagnosis(owner):
    plant = plants.objects.create(name='Fern', cientific_name='Nephrolepis', user=owner)
    d = diagnosis.objects.create(
        name='Leaf spot', description='Brown spots', plant=plant,
        healthProbability='0.6000', aiProvider='test', rawAiResponse={},
    )
    diagnosisProblem.objects.create(diagnosis=d, problemName='Fungus', probability='0.7000')
    return d


class UserDiagnosisTests(APITestCase):
    def setUp(self):
        self.owner = make_user('owner')
        self.other = make_user('other')
        self.diag = make_diagnosis(self.owner)
        self.detail_url = f'/api/user_diagnoses/{self.diag.id}/'

    def test_owner_sees_own_diagnosis_with_problems(self):
        self.client.force_authenticate(self.owner)
        res = self.client.get(self.detail_url)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data['diagnosisProblems'][0]['problemName'], 'Fungus')

    def test_other_user_cannot_see_or_delete_it(self):
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(self.detail_url).status_code, 404)
        self.assertEqual(self.client.delete(self.detail_url).status_code, 404)
        self.assertEqual(self.client.get('/api/user_diagnoses/').data, [])
        self.assertTrue(diagnosis.objects.filter(id=self.diag.id).exists())

    def test_owner_can_delete_it(self):
        self.client.force_authenticate(self.owner)
        self.assertEqual(self.client.delete(self.detail_url).status_code, 204)
        self.assertFalse(diagnosisProblem.objects.exists())  # problems go too

    def test_users_cannot_edit_diagnoses(self):
        self.client.force_authenticate(self.owner)
        self.assertEqual(self.client.patch(self.detail_url, {'name': 'X'}).status_code, 405)

    def test_full_list_is_admin_only(self):
        self.client.force_authenticate(self.owner)
        self.assertEqual(self.client.get('/api/diagnoses/').status_code, 403)
        self.client.force_authenticate(make_user('admin', is_staff=True))
        self.assertEqual(len(self.client.get('/api/diagnoses/').data), 1)
