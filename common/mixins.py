from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin

class StaffOrOwnerMixin(LoginRequiredMixin, UserPassesTestMixin):
    raise_exception = True
    allow_owner = False
    owner_field = "owner"

    def test_func(self):
        user = self.request.user
        if not user.is_authenticated:
            return False

        if user.is_staff or user.is_superuser:
            return True

        if self.allow_owner:
            obj = self.get_object()
            owner = getattr(obj, self.owner_field, None)
            return owner == user

        return False