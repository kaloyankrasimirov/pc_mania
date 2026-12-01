from django.urls import path

from builds.views import BuildListView, BuildDetailView

app_name = "builds"

urlpatterns = [
    path("", BuildListView.as_view(), name="list"),
    path("<int:pk>/", BuildDetailView.as_view(), name="detail"),
]