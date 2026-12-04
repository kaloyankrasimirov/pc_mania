from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import DetailView, ListView, CreateView, UpdateView, DeleteView

from benchmarks.forms import BenchmarkResultForm
from benchmarks.models import BenchmarkResult, WorkloadTag
from common.mixins import StaffOrOwnerMixin

BENCHMARK_SORT_OPTIONS = {
    "newest": ("-created_at", "-pk"),
    "oldest": ("created_at", "pk"),
    "fps_desc": ("-avg_fps", "-created_at", "-pk"),
    "fps_asc": ("avg_fps", "-created_at", "-pk"),
    "score_desc": ("-score", "-created_at", "-pk"),
    "temp_desc": ("-max_temp_c", "-created_at", "-pk"),
}


class BenchmarkListView(ListView):
    model = BenchmarkResult
    template_name = 'benchmarks/benchmark_list.html'
    context_object_name = 'benchmarks'


    def get_queryset(self):
        queryset = BenchmarkResult.objects.select_related('build', 'author').prefetch_related('tags')

        search_query = self.request.GET.get('q', '').strip()
        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query)
                | Q(notes__icontains=search_query)
                | Q(build__name__icontains=search_query)
            )

        resolution = self.request.GET.get("resolution", "").strip()
        if resolution in BenchmarkResult.ResolutionChoices.values:
            queryset = queryset.filter(resolution=resolution)

        tag_id = self.request.GET.get("tag", "").strip()
        if tag_id.isdigit():
            queryset = queryset.filter(tags__id=int(tag_id)).distinct()

        sort_key = self.request.GET.get("sort", "newest").strip()
        order_fields = BENCHMARK_SORT_OPTIONS.get(sort_key, BENCHMARK_SORT_OPTIONS["newest"])
        return queryset.order_by(*order_fields)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["resolutions"] = BenchmarkResult.ResolutionChoices.choices
        context["tags"] = WorkloadTag.objects.order_by("name")
        context["current_q"] = self.request.GET.get("q", "").strip()
        context["current_resolution"] = self.request.GET.get("resolution", "").strip()
        context["current_tag"] = self.request.GET.get("tag", "").strip()
        context["current_sort"] = self.request.GET.get("sort", "newest").strip()
        return context

class BenchmarkDetailView(DetailView):
    model = BenchmarkResult
    template_name = 'benchmarks/benchmark_detail.html'
    context_object_name = 'benchmark'

    def get_queryset(self):
        return BenchmarkResult.objects.select_related('build', 'author').prefetch_related('tags')

class BenchmarkCreateView(LoginRequiredMixin, CreateView):
    model = BenchmarkResult
    form_class = BenchmarkResultForm
    template_name = "benchmarks/benchmark_form.html"
    success_url = reverse_lazy("benchmarks:list")

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)


class BenchmarkUpdateView(StaffOrOwnerMixin, UpdateView):
    model = BenchmarkResult
    form_class = BenchmarkResultForm
    template_name = "benchmarks/benchmark_form.html"
    context_object_name = "benchmark"
    allow_owner = True
    owner_field = "author"
    success_url = reverse_lazy("benchmarks:list")


class BenchmarkDeleteView(StaffOrOwnerMixin, DeleteView):
    model = BenchmarkResult
    template_name = "common/confirm_delete.html"
    context_object_name = "benchmark"
    allow_owner = True
    owner_field = "author"
    success_url = reverse_lazy("benchmarks:list")