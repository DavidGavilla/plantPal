"""
JWT flow tests: register -> (already logged in) -> me -> refresh -> logout.

Run with: python manage.py test user
Django builds a throwaway test database, so your real db.sqlite3 is never touched.
"""

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import User

PASSWORD = 'Plant-Pal-2026!'


class RegisterLogsInTests(APITestCase):
    def register(self, email: str = 'Ana@Example.com'):
        return self.client.post(
            reverse('register'),
            {'email': email, 'password': PASSWORD, 'first_name': 'Ana', 'last_name': 'Ruiz'},
            format='json',
        )

    def test_register_returns_user_and_both_tokens(self):
        response = self.register()

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
        self.assertEqual(response.data['user']['email'], 'ana@example.com')
        self.assertNotIn('password', response.data['user'])

    def test_access_token_from_register_opens_me(self):
        access = self.register().data['access']

        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access}')
        response = self.client.get(reverse('me'))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['email'], 'ana@example.com')

    def test_me_without_token_is_rejected(self):
        response = self.client.get(reverse('me'))

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_duplicate_email_gives_400_and_no_tokens(self):
        self.register()
        response = self.register(email='ana@example.com')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertNotIn('access', response.data)
        self.assertEqual(User.objects.count(), 1)


class TimezoneTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(email='ana@example.com', password=PASSWORD)
        self.client.force_authenticate(self.user)

    def test_default_timezone_is_utc(self):
        self.assertEqual(self.client.get(reverse('me')).data['timezone'], 'UTC')

    def test_valid_timezone_is_saved(self):
        response = self.client.patch(reverse('me'), {'timezone': 'Europe/Madrid'}, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.timezone, 'Europe/Madrid')

    def test_invalid_timezone_is_rejected(self):
        response = self.client.patch(reverse('me'), {'timezone': 'Mars/Olympus'}, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('timezone', response.data)


class LoginRefreshLogoutTests(APITestCase):
    def setUp(self):
        User.objects.create_user(email='leo@example.com', password=PASSWORD)

    def login(self):
        return self.client.post(
            reverse('login'), {'email': 'leo@example.com', 'password': PASSWORD}, format='json'
        )

    def test_login_returns_both_tokens(self):
        response = self.login()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_login_with_wrong_password_is_rejected(self):
        response = self.client.post(
            reverse('login'), {'email': 'leo@example.com', 'password': 'wrong'}, format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_refresh_rotates_and_old_refresh_stops_working(self):
        old_refresh = self.login().data['refresh']

        first = self.client.post(reverse('token_refresh'), {'refresh': old_refresh}, format='json')
        second = self.client.post(reverse('token_refresh'), {'refresh': old_refresh}, format='json')

        self.assertEqual(first.status_code, status.HTTP_200_OK)
        self.assertIn('access', first.data)
        self.assertIn('refresh', first.data)  # ROTATE_REFRESH_TOKENS
        self.assertEqual(second.status_code, status.HTTP_401_UNAUTHORIZED)  # BLACKLIST_AFTER_ROTATION

    def test_logout_blacklists_refresh_token(self):
        refresh = self.login().data['refresh']

        logout = self.client.post(reverse('logout'), {'refresh': refresh}, format='json')
        reuse = self.client.post(reverse('token_refresh'), {'refresh': refresh}, format='json')

        self.assertEqual(logout.status_code, status.HTTP_200_OK)
        self.assertEqual(reuse.status_code, status.HTTP_401_UNAUTHORIZED)
