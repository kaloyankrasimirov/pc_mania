from django.urls import path

from .views import TuningProfileDetailView, TuningProfileListView, TuningProfileUpdateView, TuningProfileDeleteView, \
    TuningProfileCreateView

app_name = "tuning"

urlpatterns = [
    path("", TuningProfileListView.as_view(), name="list"),
    path("<int:pk>/", TuningProfileDetailView.as_view(), name="detail"),
    path("create/", TuningProfileCreateView.as_view(), name="create"),
    path("<int:pk>/edit/", TuningProfileUpdateView.as_view(), name="update"),
    path("<int:pk>/delete/", TuningProfileDeleteView.as_view(), name="delete"),
]