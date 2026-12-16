from django.views.generic import TemplateView

from benchmarks.models import BenchmarkResult
from builds.models import Build
from components.models import Components
from tuning.models import TuningProfile


class HomeView(TemplateView):
    template_name = "common/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        public_builds = Build.objects.filter(is_public=True).select_related("owner")

        context["builds_count"] = public_builds.count()
        context["components_count"] = Components.objects.count()
        context["tuning_count"] = TuningProfile.objects.count()
        context["benchmarks_count"] = BenchmarkResult.objects.count()

        context["recent_builds"] = public_builds.order_by("-created_at")[:5]
        context["recent_benchmarks"] = (
            BenchmarkResult.objects.select_related("build", "author")
            .filter(build__is_public=True)
            .order_by("-created_at")[:5]
        )
        return context