from django.urls import path

from .views import TuningProfileDetailView, TuningProfileListView

app_name = "tuning"

urlpatterns = [
    path("", TuningProfileListView.as_view(), name="list"),
    path("<int:pk>/", TuningProfileDetailView.as_view(), name="detail"),
]