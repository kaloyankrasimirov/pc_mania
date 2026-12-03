from django.urls import path

from builds.views import BuildListView, BuildDetailView, BuildCreateView, BuildUpdateView, BuildDeleteView

app_name = "builds"

urlpatterns = [
    path("", BuildListView.as_view(), name="list"),
    path("<int:pk>/", BuildDetailView.as_view(), name="detail"),
    path("create/", BuildCreateView.as_view(), name="create"),
    path("<int:pk>/edit/", BuildUpdateView.as_view(), name="update"),
    path("<int:pk>/delete/", BuildDeleteView.as_view(), name="delete"),
]