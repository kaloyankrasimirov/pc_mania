from django.urls import path

from benchmarks.views import BenchmarkDetailView, BenchmarkListView, BenchmarkCreateView, BenchmarkUpdateView, \
    BenchmarkDeleteView, WorkloadTagListView, WorkloadTagCreateView

app_name = 'benchmarks'

urlpatterns = [
    path("", BenchmarkListView.as_view(), name="list"),
    path("<int:pk>/", BenchmarkDetailView.as_view(), name="detail"),
    path("create/", BenchmarkCreateView.as_view(), name="create"),
    path("<int:pk>/edit/", BenchmarkUpdateView.as_view(), name="update"),
    path("<int:pk>/delete/", BenchmarkDeleteView.as_view(), name="delete"),
    path("tags/", WorkloadTagListView.as_view(), name="tag_list"),
    path("tags/create/", WorkloadTagCreateView.as_view(), name="tag_create"),

]