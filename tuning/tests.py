from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.urls import reverse
from builds.models import Build
from tuning.forms import TuningProfileForm
from tuning.models import TuningProfile

User = get_user_model()

class TuningTests(TestCase):
    def setUp(self):
        self.password = "StrongPass123!"
        self.owner = User.objects.create_user(
            username="owneruser",
            password=self.password,
        )
        self.other_user = User.objects.create_user(
            username="otheruser",
            password=self.password,
        )
        self.build = Build.objects.create(
            owner=self.owner,
            title="Daily Gaming Rig",
            is_public=True,
        )
        self.profile = TuningProfile.objects.create(
            build=self.build,
            author=self.owner,
            name="PBO2 Undervolt",
            cpu_boost_mhz=200,
            gpu_core_mhz=3050,
            gpu_mem_mhz=2614,
            notes="Stable in OCCT.",
        )


    def test_tuning_profile_str_and_clock_validation(self):
        self.assertEqual(str(self.profile), 'PBO2 Undervolt')

        invalid_profile = TuningProfile(
            build=self.build,
            author=self.owner,
            name='Unrealistic OC',
            cpu_boost_mhz=7000,
            gpu_core_mhz=4500,
            gpu_mem_mhz=3500,
        )
        with self.assertRaises(ValidationError) as ctx:
            invalid_profile.full_clean()

        self.assertIn('cpu_boost_mhz', ctx.exception.message_dict)
        self.assertIn('gpu_core_mhz', ctx.exception.message_dict)
        self.assertIn('gpu_mem_mhz', ctx.exception.message_dict)


    def test_tuning_form_rejects_empty_clock_settings(self):
        form = TuningProfileForm(
            data={
                'build': self.build.pk,
                'name': 'Stock Profile',
                'cpu_boost_mhz': 0,
                'gpu_core_mhz': '',
                'gpu_mem_mhz': '',
                'notes': 'No changes',
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn('__all__', form.errors)


    def test_tuning_list_and_detail_views_return_200(self):
        list_response = self.client.get(reverse('tuning:list'))
        self.assertEqual(list_response.status_code, 200)
        self.assertContains(list_response, 'PBO2 Undervolt')

        detail_response = self.client.get(
            reverse('tuning:detail', kwargs={'pk': self.profile.pk})
        )
        self.assertEqual(detail_response.status_code, 200)
        self.assertContains(detail_response, 'PBO2 Undervolt')


    def test_authenticated_user_can_create_tuning_profile(self):
        self.client.login(username='owneruser', password=self.password)
        response = self.client.post(
            reverse('tuning:create'),
            {
                'build': self.build.pk,
                'name': 'Quiet Curve',
                'cpu_boost_mhz': 100,
                'gpu_core_mhz': 2950,
                'gpu_mem_mhz': 2500,
                'notes': 'Low fan RPM',
            },
        )
        self.assertEqual(response.status_code, 302)
        created = TuningProfile.objects.get(name='Quiet Curve')
        self.assertEqual(created.author, self.owner)


    def test_non_owner_cannot_edit_or_delete_tuning_profile(self):
        self.client.login(username='otheruser', password=self.password)

        edit_response = self.client.get(
            reverse('tuning:update', kwargs={'pk': self.profile.pk})
        )

        delete_response = self.client.post(
            reverse('tuning:delete', kwargs={'pk': self.profile.pk})
        )
        self.assertEqual(edit_response.status_code, 403)
        self.assertEqual(delete_response.status_code, 403)
        self.assertTrue(TuningProfile.objects.filter(pk=self.profile.pk).exists())


