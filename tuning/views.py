from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import DetailView, ListView, CreateView, UpdateView, DeleteView

from common.mixins import StaffOrOwnerMixin
from tuning.forms import TuningProfileForm
from tuning.models import TuningProfile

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
    paginate_by = 10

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


class TuningProfileCreateView(LoginRequiredMixin, CreateView):
    model = TuningProfile
    form_class = TuningProfileForm
    template_name = "tuning/tuningprofile_form.html"
    success_url = reverse_lazy("tuning:list")

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs


class TuningProfileUpdateView(StaffOrOwnerMixin, UpdateView):
    model = TuningProfile
    form_class = TuningProfileForm
    template_name = "tuning/tuningprofile_form.html"
    context_object_name = "tuning_profile"
    allow_owner = True
    owner_field = "author"
    success_url = reverse_lazy("tuning:list")


class TuningProfileDeleteView(StaffOrOwnerMixin, DeleteView):
    model = TuningProfile
    template_name = "common/confirm_delete.html"
    context_object_name = "tuning_profile"
    allow_owner = True
    owner_field = "author"
    success_url = reverse_lazy("tuning:list")