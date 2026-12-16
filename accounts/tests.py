from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from accounts.models import Profile

User = get_user_model()

class AccountsTests(TestCase):
    def setUp(self):
        self.username = 'testuser'
        self.password = 'StrongPass123!'
        self.user = User.objects.create_user(
            username=self.username,
            email='test@example.com',
            password=self.password,
        )

    def test_profile_auto_created_and_str(self):
        profile = self.user.profile
        self.assertEqual(str(profile), self.username)

        profile.display_name = 'Test Rig Builder'
        profile.save()
        self.assertEqual(str(profile), 'Test Rig Builder')


    def test_register_creates_user_and_populates_profile(self):
        response = self.client.post(
            reverse('accounts:register'),
            {
                'username': 'newbuilder',
                'email': 'new@example.com',
                'display_name': 'New Builder',
                'favorite_platform': 'AM5',
                'password1': 'ComplexPass987!',
                'password2': 'ComplexPass987!',
            },
        )
        self.assertEqual(response.status_code, 302)

        new_user = User.objects.get(username='newbuilder')
        self.assertEqual(new_user.email, 'new@example.com')
        self.assertEqual(new_user.profile.display_name, 'New Builder')
        self.assertEqual(new_user.profile.favorite_platform, 'AM5')


    def test_anonymous_user_redirected_from_profile_views(self):
        for url_name in ('accounts:profile', 'accounts:profile_edit'):
            response = self.client.get(reverse(url_name))
            self.assertEqual(response.status_code, 302)
            self.assertIn(reverse('accounts:login'), response.url)


    def test_authenticated_user_can_view_and_edit_profile(self):
        self.client.login(username=self.username, password=self.password)
        profile_response = self.client.get(reverse('accounts:profile'))
        self.assertEqual(profile_response.status_code, 200)

        edit_response = self.client.post(
            reverse('accounts:profile_edit'),
            {
                'display_name': 'Updated Name',
                'bio': 'Custom water-cooled builds.',
                'favorite_platform': 'AM4',
            },
        )
        self.assertEqual(edit_response.status_code, 302)

        self.user.profile.refresh_from_db()
        self.assertEqual(self.user.profile.display_name, 'Updated Name')
        self.assertEqual(self.user.profile.bio, 'Custom water-cooled builds.')
        self.assertEqual(self.user.profile.favorite_platform, 'AM4')


    def test_login_and_logout_flow(self):
        login_response = self.client.post(
            reverse('accounts:login'),
            {'username': self.username, 'password': self.password},
        )
        self.assertEqual(login_response.status_code, 302)
        self.assertEqual(self.client.get(reverse("accounts:profile")).status_code, 200)

        logout_response = self.client.post(reverse('accounts:logout'))
        self.assertEqual(login_response.status_code, 302)
        self.assertEqual(self.client.get(reverse("accounts:profile")).status_code, 302)

