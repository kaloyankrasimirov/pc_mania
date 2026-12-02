from django.db.models import Q
from django.views.generic import DetailView, ListView

from .models import TuningProfile

TUNING_SORT_OPTIONS = {
    "newest": ("-pk",),
    "name": ("name", "pk"),
    "name_desc": ("-name", "-pk"),
    "cpu_desc": ("-cpu_boost_mhz", "-pk"),
    "gpu_core_desc": ("-gpu_core_mhz", "-pk"),
    "gpu_mem_desc": ("-gpu_mem_mhz", "-pk"),
}


class TuningProfileListView(ListView):
    model = TuningProfile
    template_name = "tuning/tuningprofile_list.html"
    context_object_name = "tuning_profiles"

    def get_queryset(self):
        queryset = TuningProfile.objects.select_related("build", "author")

        search_query = self.request.GET.get("q", "").strip()
        if search_query:
            queryset = queryset.filter(
                Q(name__icontains=search_query)
                | Q(notes__icontains=search_query)
                | Q(build__title__icontains=search_query)
            )

        sort_key = self.request.GET.get("sort", "newest").strip()
        order_fields = TUNING_SORT_OPTIONS.get(sort_key, TUNING_SORT_OPTIONS["newest"])
        return queryset.order_by(*order_fields)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["current_q"] = self.request.GET.get("q", "").strip()
        context["current_sort"] = self.request.GET.get("sort", "newest").strip()
        return context


class TuningProfileDetailView(DetailView):
    model = TuningProfile
    template_name = "tuning/tuningprofile_detail.html"
    context_object_name = "tuning_profile"

    def get_queryset(self):
        return TuningProfile.objects.select_related("build", "author")