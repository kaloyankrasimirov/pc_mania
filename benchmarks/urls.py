from django.urls import path

from benchmarks.views import BenchmarkDetailView, BenchmarkListView

app_name = 'benchmarks'

urlpatterns = [
    path("", BenchmarkListView.as_view(), name="list"),
    path("<int:pk>/", BenchmarkDetailView.as_view(), name="detail"),
]