from django.db import models
from django.db. models import Q
from django.views.generic import DetailView, ListView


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


    def get_queryset(self):
        queryset = Build.objects.select_related('owner').prefetch_related('components')

        if self.request.user.is_authenticated:
            queryset = queryset.filter(Q(is_public=True) | Q(owner=self.request.user))
        else:
            queryset = queryset.filter(is_public=True)

        search_query = self.request.GET.get('q', '').strip()
        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query) | Q(description__icontains=search_query)
            )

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