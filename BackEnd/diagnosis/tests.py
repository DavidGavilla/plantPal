from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from diagnosis.models import diagnosis, diagnosisProblem
from plant.models import plants


def make_user(username):
    return get_user_model().objects.create_user(username=username, email=f'{username}@example.com', password='pass12345')


def make_diagnosis(plant):
    d = diagnosis.objects.create(
        name='Leaf spot', description='Brown spots', plant=plant,
        healthProbability='0.6000', aiProvider='test', rawAiResponse={},
    )
    diagnosisProblem.objects.create(diagnosis=d, problemName='Fungus', probability='0.7000')
    return d


class DiagnosisOwnershipTests(APITestCase):
    def setUp(self):
        self.owner = make_user('owner')
        self.other = make_user('other')
        self.diag = make_diagnosis(plants.objects.create(name='Fern', cientific_name='Nephrolepis', user=self.owner))

    def test_owner_sees_own_diagnosis_with_problems(self):
        self.client.force_authenticate(self.owner)
        res = self.client.get(f'/api/diagnoses_with_problems/{self.diag.id}/')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data['diagnosisProblems'][0]['problemName'], 'Fungus')

    def test_other_user_gets_404(self):
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(f'/api/diagnoses/{self.diag.id}/').status_code, 404)
        self.assertEqual(self.client.get('/api/user_diagnoses/').data, [])

    def test_diagnosis_list_is_admin_only(self):
        self.client.force_authenticate(self.owner)
        self.assertEqual(self.client.get('/api/diagnoses/').status_code, 403)


class PlantWriteTests(APITestCase):
    def setUp(self):
        self.owner = make_user('owner')
        self.other = make_user('other')

    def test_create_sets_owner_from_login(self):
        self.client.force_authenticate(self.owner)
        res = self.client.post('/api/plants/create/', {'name': 'Fern', 'cientific_name': 'Nephrolepis', 'user': self.other.id})
        self.assertEqual(res.status_code, 201)
        self.assertEqual(plants.objects.get(id=res.data['id']).user, self.owner)

    def test_cannot_update_someone_elses_plant(self):
        plant = plants.objects.create(name='Fern', cientific_name='Nephrolepis', user=self.owner)
        self.client.force_authenticate(self.other)
        res = self.client.put(f'/api/plants/{plant.id}/update/', {'name': 'X', 'cientific_name': 'Y'})
        self.assertEqual(res.status_code, 404)

    def test_logged_out_is_rejected(self):
        self.assertEqual(self.client.post('/api/plants/create/', {}).status_code, 401)  # 401: BasicAuthentication is first
