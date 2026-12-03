from django.urls import path

from components.views import ComponentDetailView, ComponentListView, ComponentCreateView, ComponentUpdateView, \
    ComponentDeleteView

app_name = 'components'

urlpatterns = [
    path('', ComponentListView.as_view(), name='list'),
    path('<int:pk>/', ComponentDetailView.as_view(), name='detail'),
    path("create/", ComponentCreateView.as_view(), name="create"),
    path("<int:pk>/edit/", ComponentUpdateView.as_view(), name="update"),
    path("<int:pk>/delete/", ComponentDeleteView.as_view(), name="delete"),
]