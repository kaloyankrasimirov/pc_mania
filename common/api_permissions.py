from rest_framework import permissions

class IsOwnerOrStaffOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True

        if not request.user or not request.user.is_authenticated:
            return False

        if request.user.is_staff or request.user.is_superuser:
            return True

        owner_field = getattr(view, 'owner_field', 'owner')

        return getattr(obj, owner_field, None) == request.user