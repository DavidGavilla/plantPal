import shutil
import tempfile
from io import BytesIO

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from PIL import Image
from rest_framework.test import APITestCase

from plant.models import plantPhoto, plants

# Uploaded photos go to a temporary folder that is deleted after the tests.
TEST_MEDIA = tempfile.mkdtemp()


def make_user(username, **extra):
    return get_user_model().objects.create_user(
        username=username, email=f'{username}@example.com', password='pass12345', **extra
    )


def make_image():
    buffer = BytesIO()
    Image.new('RGB', (1, 1)).save(buffer, format='PNG')
    return SimpleUploadedFile('leaf.png', buffer.getvalue(), content_type='image/png')


class UserPlantTests(APITestCase):
    def setUp(self):
        self.owner = make_user('owner')
        self.other = make_user('other')
        self.plant = plants.objects.create(name='Fern', cientific_name='Nephrolepis', user=self.owner)
        self.detail_url = f'/api/user_plants/{self.plant.id}/'

    def test_create_sets_owner_from_login(self):
        self.client.force_authenticate(self.owner)
        res = self.client.post('/api/user_plants/', {'name': 'Ivy', 'cientific_name': 'Hedera', 'user': self.other.id})
        self.assertEqual(res.status_code, 201)
        self.assertEqual(plants.objects.get(id=res.data['id']).user, self.owner)

    def test_list_only_shows_my_plants(self):
        plants.objects.create(name='Cactus', cientific_name='Cactaceae', user=self.other)
        self.client.force_authenticate(self.owner)
        names = [p['name'] for p in self.client.get('/api/user_plants/').data]
        self.assertEqual(names, ['Fern'])

    def test_owner_can_patch_and_delete(self):
        self.client.force_authenticate(self.owner)
        self.assertEqual(self.client.patch(self.detail_url, {'name': 'Big fern'}).data['name'], 'Big fern')
        self.assertEqual(self.client.delete(self.detail_url).status_code, 204)
        self.assertFalse(plants.objects.exists())

    def test_other_user_gets_404_for_everything(self):
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(self.detail_url).status_code, 404)
        self.assertEqual(self.client.patch(self.detail_url, {'name': 'X'}).status_code, 404)
        self.assertEqual(self.client.delete(self.detail_url).status_code, 404)

    def test_logged_out_is_rejected(self):
        # 401 because BasicAuthentication is the first authentication class.
        self.assertEqual(self.client.get('/api/user_plants/').status_code, 401)

    def test_all_plants_list_is_admin_only(self):
        self.client.force_authenticate(self.owner)
        self.assertEqual(self.client.get('/api/plants/').status_code, 403)


@override_settings(MEDIA_ROOT=TEST_MEDIA)
class UserPlantPhotoTests(APITestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEST_MEDIA, ignore_errors=True)

    def setUp(self):
        self.owner = make_user('owner')
        self.other = make_user('other')
        self.plant = plants.objects.create(name='Fern', cientific_name='Nephrolepis', user=self.owner)

    def test_owner_can_upload_and_delete_a_photo(self):
        self.client.force_authenticate(self.owner)
        res = self.client.post('/api/user_plant_photos/', {'plant': self.plant.id, 'photo': make_image()}, format='multipart')
        self.assertEqual(res.status_code, 201)
        self.assertEqual(self.client.delete(f"/api/user_plant_photos/{res.data['id']}/").status_code, 204)

    def test_cannot_upload_to_someone_elses_plant(self):
        self.client.force_authenticate(self.other)
        res = self.client.post('/api/user_plant_photos/', {'plant': self.plant.id, 'photo': make_image()}, format='multipart')
        self.assertEqual(res.status_code, 403)
        self.assertFalse(plantPhoto.objects.exists())
