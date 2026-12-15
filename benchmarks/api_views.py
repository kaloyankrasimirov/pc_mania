from rest_framework import generics, permissions
from benchmarks.models import BenchmarkResult
from benchmarks.serializers import BenchmarkResultSerializer
from benchmarks.tasks import process_new_benchmark
from common.api_permissions import IsOwnerOrStaffOrReadOnly


class BenchmarkListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = BenchmarkResultSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        qs = BenchmarkResult.objects.select_related('build', 'author').prefetch_related('tags')

        resolution = self.request.query_params.get('resolution', '').strip()
        if resolution in BenchmarkResult.ResolutionChoices.values:
            qs = qs.filter(resolution=resolution)

        build_id = self.request.query_params.get('build', '').strip()
        if build_id.isdigit():
            qs = qs.filter(build_id=int(build_id))

        return qs.order_by('-created_at', '-pk')

    def perform_create(self, serializers):
        benchmark = serializers.save(author=self.request.user)
        process_new_benchmark.delay(benchmark.pk)


class BenchmarkDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = BenchmarkResult.objects.select_related('build', 'author').prefetch_related('tags')
    serializer_class = BenchmarkResultSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrStaffOrReadOnly]
    owner_field = 'author'