from django.contrib.auth.mixins import LoginRequiredMixin
from django.db. models import Q
from django.urls import reverse, reverse_lazy
from django.views.generic import DetailView, ListView, CreateView, DeleteView, UpdateView

from common.mixins import StaffOrOwnerMixin
from .forms import BuildForm
from .models import Build

BUILD_SORT_OPTIONS = {
    "newest": "-created_at",
    "oldest": "created_at",
    "updated": "-updated_at",
    "title": "title",
    "title_desc": "-title",
}

class BuildListView(ListView):
    model = Build
    template_name = 'builds/build_list.html'
    context_object_name = 'builds'
    paginate_by = 10

    def get_queryset(self):
        queryset = Build.objects.select_related('owner').prefetch_related('components')

        if self.request.user.is_authenticated:
            queryset = queryset.filter(Q(is_public=True) | Q(owner=self.request.user))
        else:
            queryset = queryset.filter(is_public=True)

        search_query = self.request.GET.get('q', '').strip()
        if search_query:
            for term in search_query.split():
                queryset = queryset.filter(
                    Q(title__icontains=term)
                    | Q(description__icontains=term)
                    | Q(components__brand__icontains=term)
                    | Q(components__model__icontains=term)
                    | Q(components__spec_summary__icontains=term)
                )
            queryset = queryset.distinct()

        sort_key = self.request.GET.get('sort', 'newest')
        order_field = BUILD_SORT_OPTIONS.get(sort_key, '-created_at')
        return queryset.order_by(order_field)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['current_q'] = self.request.GET.get('q', '').strip()
        context['current_component'] = self.request.GET.get('component', '').strip()
        context['current_sort'] = self.request.GET.get('sort', 'newest')
        return context



class BuildDetailView(DetailView):
    model = Build
    template_name = 'builds/build_detail.html'
    context_object_name = 'build'

    def get_queryset(self):
        queryset = Build.objects.select_related('owner').prefetch_related('components')
        if self.request.user.is_authenticated:
            return queryset.filter(Q(is_public=True) | Q(owner=self.request.user))
        return queryset.filter(is_public=True)


class BuildCreateView(LoginRequiredMixin, CreateView):
    model = Build
    form_class = BuildForm
    template_name = "builds/build_form.html"

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("builds:detail", kwargs={"pk": self.object.pk})

class BuildUpdateView(StaffOrOwnerMixin, UpdateView):
    model = Build
    form_class = BuildForm
    template_name = "builds/build_form.html"
    allow_owner = True

    def get_success_url(self):
        return reverse("builds:detail", kwargs={"pk": self.object.pk})

class BuildDeleteView(StaffOrOwnerMixin, DeleteView):
    model = Build
    template_name = "common/confirm_delete.html"
    success_url = reverse_lazy("builds:list")
    allow_owner = True

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["cancel_url"] = reverse("builds:detail", kwargs={"pk": self.object.pk})
        return context