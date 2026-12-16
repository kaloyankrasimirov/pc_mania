from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.urls import reverse
from builds.models import Build
from components.models import Components

User = get_user_model()


class ComponentsTests(TestCase):
    def setUp(self):
        self.password = 'StrongPass123!'
        self.staff_user = User.objects.create_user(
            username='staffuser',
            password=self.password,
            is_staff=True,
        )
        self.regular_user = User.objects.create_user(
            username='regularuser',
            password=self.password,
        )
        self.cpu = Components.objects.create(
            brand='AMD',
            model='Ryzen 5 5600X',
            category=Components.CategoryChoices.CPU,
            tdp_watts=65,
            spec_summary='6-core AM4 processor',
            created_by=self.staff_user,
        )
        self.gpu = Components.objects.create(
            brand='Sapphire',
            model='RX 9070',
            category=Components.CategoryChoices.GPU,
            tdp_watts=220,
            spec_summary='RDNA 4 graphics card',
            created_by=self.staff_user,
        )


    def test_component_str_and_tdp_validation(self):
        self.assertEqual(str(self.cpu), 'AMD Ryzen 5 5600X')

        invalid_part = Components(
            brand='Generic',
            model='Space heater',
            category=Components.CategoryChoices.PSU,
            tdp_watts=1600,
        )
        with self.assertRaises(ValidationError):
            invalid_part.full_clean()


    def test_component_list_search_and_category_filter(self):
        response = self.client.get(
            reverse('components:list'),
            {'q': 'Ryzen', 'category': Components.CategoryChoices.CPU},
        )
        self.assertEqual(response.status_code, 200)
        components = list(response.context['components'])
        self.assertEqual(components, [self.cpu])


    def test_component_detail_hides_other_users_private_builds(self):
        public_build = Build.objects.create(
            owner=self.staff_user,
            title='Public Rig',
            is_public=True,
        )
        public_build.components.add(self.cpu)

        private_build = Build.objects.create(
            owner=self.staff_user,
            title='Secret Rig',
            is_public=False,
        )
        private_build.components.add(self.cpu)

        response = self.client.get(
            reverse('components:detail', kwargs={'pk': self.cpu.pk})
        )
        self.assertEqual(response.status_code, 200)
        related = list(response.context['related_builds'])
        self.assertIn(public_build, related)
        self.assertNotIn(private_build, related)


    def test_staff_can_create_component(self):
        self.client.login(username='staffuser', password=self.password)
        response = self.client.post(
            reverse('components:create'),
            {
                "brand": "Seasonic",
                "model": "Focus GX 1000W",
                "category": Components.CategoryChoices.PSU,
                "tdp_watts": 1000,
                "spec_summary": "80+ Gold modular PSU",
            }
        )
        self.assertEqual(response.status_code, 302)
        created = Components.objects.get(brand="Seasonic", model="Focus GX 1000W")
        self.assertEqual(created.created_by, self.staff_user)

    def test_non_owner_regular_user_cannot_edit_or_delete_component(self):
        self.client.login(username="regularuser", password=self.password)

        edit_response = self.client.get(
            reverse("components:update", kwargs={"pk": self.cpu.pk})
        )
        delete_response = self.client.post(
            reverse("components:delete", kwargs={"pk": self.cpu.pk})
        )
        self.assertEqual(edit_response.status_code, 403)
        self.assertEqual(delete_response.status_code, 403)
        self.assertTrue(Components.objects.filter(pk=self.cpu.pk).exists())
