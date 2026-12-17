
from django.contrib import admin
from django.urls import path, include
from benchmarks.api_views import BenchmarkDetailAPIView, BenchmarkListCreateAPIView
from builds.api_views import BuildDetailAPIView, BuildListCreateAPIView
from django.conf import settings
from django.conf.urls.static import static
urlpatterns = [
    path('', include('common.urls')),
    path('admin/', admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("builds/", include("builds.urls")),
    path("components/", include("components.urls")),
    path("benchmarks/", include("benchmarks.urls")),
    path("tuning/", include("tuning.urls")),
    path('api/builds/', BuildListCreateAPIView.as_view(), name='api-build-list'),
    path('api/builds/<int:pk>/', BuildDetailAPIView.as_view(), name='api-build-detail'),
    path('api/benchmarks/', BenchmarkListCreateAPIView.as_view(), name='api-benchmark-list'),
    path('api/benchmarks/<int:pk>/', BenchmarkDetailAPIView.as_view(), name='api-benchmark-detail'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)