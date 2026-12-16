from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.urls import reverse
from benchmarks.models import BenchmarkResult, WorkloadTag
from builds.models import Build
from decimal import Decimal

User = get_user_model()


class BenchmarksTests(TestCase):
    def setUp(self):
        self.password = "StrongPass123!"
        self.owner = User.objects.create_user(
            username="benchowner",
            password=self.password,
        )
        self.other_user = User.objects.create_user(
            username="otheruser",
            password=self.password,
        )
        self.build = Build.objects.create(
            owner=self.owner,
            title="1440p Ultrawide Rig",
            is_public=True,
        )
        self.tag = WorkloadTag.objects.create(name="Ray Tracing")
        self.benchmark = BenchmarkResult.objects.create(
            build=self.build,
            author=self.owner,
            title="Cyberpunk 2077",
            resolution=BenchmarkResult.ResolutionChoices.QHD_1440P,
            avg_fps=Decimal("102.5"),
            one_percent_low_fps=Decimal("78.0"),
            score=14250,
            max_temp_c=68,
            notes="Ultra preset, native 1440p.",
        )
        self.benchmark.tags.add(self.tag)

    def test_benchmark_and_tag_validation(self):
        self.assertEqual(str(self.benchmark), "Cyberpunk 2077 (1440p)")

        invalid_fps = BenchmarkResult(
            build=self.build,
            author=self.owner,
            title="Broken Run",
            avg_fps=Decimal("80.0"),
            one_percent_low_fps=Decimal("95.0"),
        )
        with self.assertRaises(ValidationError) as fps_ctx:
            invalid_fps.full_clean()
        self.assertIn("one_percent_low_fps", fps_ctx.exception.message_dict)

        missing_metrics = BenchmarkResult(
            build=self.build,
            author=self.owner,
            title="Empty Run",
        )
        with self.assertRaises(ValidationError):
            missing_metrics.full_clean()

        duplicate_tag = WorkloadTag(name="  ray tracing  ")
        with self.assertRaises(ValidationError) as tag_ctx:
            duplicate_tag.full_clean()
        self.assertIn("name", tag_ctx.exception.message_dict)

    def test_benchmark_list_filters_by_resolution_and_tag(self):
        BenchmarkResult.objects.create(
            build=self.build,
            author=self.owner,
            title="CS2",
            resolution=BenchmarkResult.ResolutionChoices.FHD_1080P,
            avg_fps=Decimal("320.0"),
        )

        response = self.client.get(
            reverse("benchmarks:list"),
            {
                "resolution": BenchmarkResult.ResolutionChoices.QHD_1440P,
                "tag": self.tag.pk,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Cyberpunk 2077")
        self.assertNotContains(response, "CS2")

    def test_non_owner_cannot_edit_or_delete_benchmark(self):
        self.client.login(username="otheruser", password=self.password)

        edit_response = self.client.get(
            reverse("benchmarks:update", kwargs={"pk": self.benchmark.pk})
        )
        delete_response = self.client.post(
            reverse("benchmarks:delete", kwargs={"pk": self.benchmark.pk})
        )
        self.assertEqual(edit_response.status_code, 403)
        self.assertEqual(delete_response.status_code, 403)
        self.assertTrue(BenchmarkResult.objects.filter(pk=self.benchmark.pk).exists())

    def test_authenticated_user_can_create_benchmark(self):
        self.client.login(username="benchowner", password=self.password)
        response = self.client.post(
            reverse("benchmarks:create"),
            {
                "build": self.build.pk,
                "title": "3DMark Time Spy",
                "resolution": BenchmarkResult.ResolutionChoices.QHD_1440P,
                "score": 19500,
                "max_temp_c": 65,
                "notes": "Stock fan curve.",
            },
        )
        self.assertEqual(response.status_code, 302)
        created = BenchmarkResult.objects.get(title="3DMark Time Spy")
        self.assertEqual(created.author, self.owner)

    def test_benchmark_detail_and_tag_list_return_200(self):
        detail_response = self.client.get(
            reverse("benchmarks:detail", kwargs={"pk": self.benchmark.pk})
        )
        self.assertEqual(detail_response.status_code, 200)
        self.assertContains(detail_response, "Cyberpunk 2077")

        tag_list_response = self.client.get(reverse("benchmarks:tag_list"))
        self.assertEqual(tag_list_response.status_code, 200)
        self.assertContains(tag_list_response, "Ray Tracing")