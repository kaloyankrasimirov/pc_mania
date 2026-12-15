from django.db.models import Q
from rest_framework import generics, permissions
from builds.models import Build
from builds.serializers import BuildSerializer
from common.api_permissions import IsOwnerOrStaffOrReadOnly


class BuildListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = BuildSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        qs = Build.objects.select_related('owner').prefetch_related('components')
        user = self.request.user

        if user.is_authenticated:
            if not (user.is_staff or user.is_superuser):
                qs = qs.filter(Q(is_public=True) | Q(owner=user))
        else:
            qs = qs.filter(is_public=True)

        search = self.request.query_params.get('q', '').strip()
        if search:
            qs = qs.filter(Q(title__icontains=search) | Q(description__icontains=search))

        return qs.order_by('-created_at', '-pk')

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class BuildDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class =  BuildSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrStaffOrReadOnly]
    owner_field = 'owner'

    def get_queryset(self):
        qs = Build.objects.select_related('owner').prefetch_related('components')
        user = self.request.user

        if user.is_authenticated:
            if not (user.is_staff or user.is_superuser):
                qs = qs.filter(Q(is_public=True) | Q(owner=user))
        else:
            qs = qs.filter(is_public=True)

        return qs