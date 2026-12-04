
from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView

urlpatterns = [
    path('', include('common.urls')),
    path('admin/', admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("builds/", include("builds.urls")),
    path("components/", include("components.urls")),
    path("benchmarks/", include("benchmarks.urls")),
    path("tuning/", include("tuning.urls")),
]
