from django.urls import path

from components.views import ComponentDetailView, ComponentListView


app_name = 'components'

urlpatterns = [
    path('', ComponentListView.as_view(), name='list'),
    path('<int:pk>/', ComponentDetailView.as_view(), name='detail')
]