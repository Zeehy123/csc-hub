from django.test import TestCase
from rest_framework.test import APIClient


class RegisterViewTests(TestCase):
    def test_register_endpoint_creates_user(self):
        response = APIClient().post(
            '/api/auth/register/',
            {
                'username': 'newstudent',
                'email': 'newstudent@example.com',
                'password': 'Str0ng#Pass2026',
            },
            format='json',
        )

        self.assertEqual(response.status_code, 201, response.content)
        self.assertTrue(response.data['id'])
