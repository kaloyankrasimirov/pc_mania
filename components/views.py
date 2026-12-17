from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import DetailView, ListView
from django.views.generic.edit import CreateView, UpdateView, DeleteView
from django.contrib import messages
from builds.models import Build
from common.mixins import StaffOrOwnerMixin
from components.forms import ComponentForm, ComponentFilterForm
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
    context_object_name = "components"
    template_name = "components/component_list.html"
    paginate_by = 10

    def get_filter_form(self):
        if not hasattr(self, "_filter_form"):
            self._filter_form = ComponentFilterForm(self.request.GET or None)
        return self._filter_form

    def get_queryset(self):
        queryset = Components.objects.select_related("created_by")
        form = self.get_filter_form()
        sort_key = "brand"

        if form.is_valid():
            q = form.cleaned_data.get("q")
            if q:
                queryset = queryset.filter(
                    Q(brand__icontains=q)
                    | Q(model__icontains=q)
                    | Q(spec_summary__icontains=q)
                )

            category = form.cleaned_data.get("category")
            if category:
                queryset = queryset.filter(category=category)

            min_tdp = form.cleaned_data.get("min_tdp")
            if min_tdp is not None:
                queryset = queryset.filter(tdp_watts__gte=min_tdp)

            max_tdp = form.cleaned_data.get("max_tdp")
            if max_tdp is not None:
                queryset = queryset.filter(tdp_watts__lte=max_tdp)

            sort_key = form.cleaned_data.get("sort") or "brand"

        order_fields = COMPONENT_SORT_OPTIONS.get(sort_key, ("brand", "model", "pk"))
        return queryset.order_by(*order_fields)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["filter_form"] = self.get_filter_form()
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


class ComponentCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Components
    form_class = ComponentForm
    template_name = 'components/component_form.html'
    success_url = reverse_lazy('components:list')

    def test_func(self):
        return self.request.user.is_staff

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, f"Component '{self.object}' was added to the catalog.",)
        return response

class ComponentUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Components
    form_class = ComponentForm
    template_name = 'components/component_form.html'
    success_url = reverse_lazy('components:list')

    def test_func(self):
        return self.request.user.is_staff


    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['lock_identity'] = True
        return kwargs

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"Component {self.object} was updated")
        return response


class ComponentDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Components
    template_name = "common/confirm_delete.html"
    context_object_name = "component"
    success_url = reverse_lazy("components:list")

    def test_func(self):
        return self.request.user.is_staff

    def form_valid(self, form):
        component_label = str(self.object)
        response = super().form_valid(form)
        messages.success(
            self.request,
            f'Component "{component_label}" was deleted.',
        )
        return response
