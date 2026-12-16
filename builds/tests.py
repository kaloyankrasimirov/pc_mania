from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.urls import reverse
from rest_framework.test import APIClient
from builds.models import Build
from components.models import Components

User = get_user_model()

class BuildsTests(TestCase):
    def setUp(self):
        self.password = 'StrongPass123!'
        self.owner = User.objects.create_user(
            username='buildowner',
            password = self.password,
        )
        self.other_user = User.objects.create_user(
            username='otheruser',
            password=self.password,
        )
        self.cpu = Components.objects.create(
            brand="AMD",
            model="Ryzen 5 5600X",
            category=Components.CategoryChoices.CPU,
            tdp_watts=65,
        )
        self.public_build = Build.objects.create(
            owner=self.owner,
            title="Public Gaming Rig",
            description="1440p daily driver.",
            is_public=True,
        )
        self.public_build.components.add(self.cpu)

        self.private_build = Build.objects.create(
            owner=self.owner,
            title="Private Test Bench",
            description="Internal testing only.",
            is_public=False,
        )

    def test_build_str_and_title_validation(self):
        self.assertEqual(str(self.public_build), "Public Gaming Rig")

        invalid_build = Build(
            owner=self.owner,
            title="PC",
            is_public=True,
        )
        with self.assertRaises(ValidationError) as ctx:
            invalid_build.full_clean()

        self.assertIn("title", ctx.exception.message_dict)

    def test_build_list_hides_other_users_private_builds(self):
        response = self.client.get(reverse("builds:list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Public Gaming Rig")
        self.assertNotContains(response, "Private Test Bench")

    def test_authenticated_user_can_create_build(self):
        self.client.login(username="buildowner", password=self.password)
        response = self.client.post(
            reverse("builds:create"),
            {
                "title": "Silent Workstation",
                "description": "Low-noise productivity build.",
                "components": [self.cpu.pk],
                "is_public": True,
            },
        )
        self.assertEqual(response.status_code, 302)
        created = Build.objects.get(title="Silent Workstation")
        self.assertEqual(created.owner, self.owner)
        self.assertIn(self.cpu, created.components.all())

    def test_non_owner_cannot_edit_or_delete_build(self):
        self.client.login(username="otheruser", password=self.password)

        edit_response = self.client.get(
            reverse("builds:update", kwargs={"pk": self.public_build.pk})
        )
        delete_response = self.client.post(
            reverse("builds:delete", kwargs={"pk": self.public_build.pk})
        )
        self.assertEqual(edit_response.status_code, 403)
        self.assertEqual(delete_response.status_code, 403)
        self.assertTrue(Build.objects.filter(pk=self.public_build.pk).exists())

    def test_builds_api_list_and_create(self):
        api_client = APIClient()

        list_response = api_client.get("/api/builds/")
        self.assertEqual(list_response.status_code, 200)
        titles = [item["title"] for item in list_response.data]
        self.assertIn("Public Gaming Rig", titles)
        self.assertNotIn("Private Test Bench", titles)

        api_client.force_authenticate(user=self.owner)
        create_response = api_client.post(
            "/api/builds/",
            {
                "title": "API Created Rig",
                "description": "Created via DRF.",
                "is_public": True,
            },
            format="json",
        )
        self.assertEqual(create_response.status_code, 201)
        created = Build.objects.get(title="API Created Rig")
        self.assertEqual(created.owner, self.owner)