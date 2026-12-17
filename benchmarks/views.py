from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import DetailView, ListView, CreateView, UpdateView, DeleteView

from benchmarks.forms import BenchmarkResultForm, WorkloadTagForm, BenchmarkFilterForm
from benchmarks.models import BenchmarkResult, WorkloadTag
from common.mixins import StaffOrOwnerMixin
from benchmarks.tasks import process_new_benchmark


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
    template_name = "benchmarks/benchmark_list.html"
    context_object_name = "benchmarks"
    paginate_by = 10

    def get_filter_form(self):
        if not hasattr(self, "_filter_form"):
            self._filter_form = BenchmarkFilterForm(self.request.GET or None)
        return self._filter_form

    def get_queryset(self):
        queryset = BenchmarkResult.objects.select_related("build", "author").prefetch_related("tags")
        form = self.get_filter_form()
        sort_key = "newest"

        if form.is_valid():
            q = form.cleaned_data.get("q")
            if q:
                queryset = queryset.filter(
                    Q(title__icontains=q)
                    | Q(notes__icontains=q)
                    | Q(build__title__icontains=q)
                )

            resolution = form.cleaned_data.get("resolution")
            if resolution:
                queryset = queryset.filter(resolution=resolution)

            tag = form.cleaned_data.get("tag")
            if tag:
                queryset = queryset.filter(tags=tag).distinct()

            min_avg_fps = form.cleaned_data.get("min_avg_fps")
            if min_avg_fps is not None:
                queryset = queryset.filter(avg_fps__gte=min_avg_fps)

            max_temp_c = form.cleaned_data.get("max_temp_c")
            if max_temp_c is not None:
                queryset = queryset.filter(max_temp_c__lte=max_temp_c)

            sort_key = form.cleaned_data.get("sort") or "newest"

        order_fields = BENCHMARK_SORT_OPTIONS.get(sort_key, BENCHMARK_SORT_OPTIONS["newest"])
        return queryset.order_by(*order_fields)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["filter_form"] = self.get_filter_form()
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
        response = super().form_valid(form)
        process_new_benchmark.delay(self.object.pk)
        return response

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs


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


class WorkloadTagListView(ListView):
    model = WorkloadTag
    template_name = "benchmarks/tag_list.html"
    context_object_name = "tags"

    def get_queryset(self):
        return WorkloadTag.objects.prefetch_related("benchmarks").order_by("name")


class WorkloadTagCreateView(LoginRequiredMixin, CreateView):
    model = WorkloadTag
    form_class = WorkloadTagForm
    template_name = "benchmarks/tag_form.html"
    success_url = reverse_lazy("benchmarks:tag_list")