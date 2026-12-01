from django.db.models import Q
from django.views.generic import DetailView, ListView

from builds.models import Build
from components.models import Components

COMPONENT_SORT_OPTIONS = {
    "newest": ("-pk",),
    "brand": ("brand", "model", "pk"),
    "brand_desc": ("-brand", "-model", "-pk"),
    "tdp_high": ("-tdp_watts", "pk"),
    "tdp_low": ("tdp_watts", "pk"),
}

class ComponentListView(ListView):
    model = Components
    template_name = 'components/component_list.html'

    def get_queryset(self):
        queryset = Components.objects.select_related('created_by')

        search_query = self.request.GET.get('q', '').strip()
        if search_query:
            queryset = queryset.filter(
                Q(brand__icontains=search_query)
                | Q(model__icontains=search_query)
                | Q(spec_summary__icontains=search_query)
            )

        category = self.request.GET.get('category', '').strip()
        if category in Components.CategoryChoices.values:
            queryset = queryset.filter(category=category)

        sort_key = self.request.GET.get('sort', 'brand')
        order_fields = COMPONENT_SORT_OPTIONS.get(sort_key, ('brand', 'model', 'pk'))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["categories"] = Components.CategoryChoices.choices
        context["current_q"] = self.request.GET.get("q", "").strip()
        context["current_category"] = self.request.GET.get("category", "").strip()
        context["current_sort"] = self.request.GET.get("sort", "brand")
        return context


class ComponentDetailView(DetailView):
    model = Components
    template_name = "components/component_detail.html"
    context_object_name = "component"

    def get_queryset(self):
        return Components.objects.select_related("created_by")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        visible_builds = Build.objects.select_related("owner").filter(
            components=self.object
        )
        if self.request.user.is_authenticated:
            visible_builds = visible_builds.filter(
                Q(is_public=True) | Q(owner=self.request.user)
            )
        else:
            visible_builds = visible_builds.filter(is_public=True)
        context["related_builds"] = visible_builds.order_by("-created_at")
        return context