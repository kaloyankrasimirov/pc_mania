from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.decorators.http import require_POST
from benchmarks.models import BenchmarkResult
from builds.models import Build
from accounts.forms import ProfileForm, RegisterForm


def register_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:profile')

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created. Welcome!')
            return redirect('accounts:profile')
    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        for field in form.fields.values():
            field.widget.attrs['class'] = 'form-control'
        return form

@method_decorator(require_POST, name="dispatch")
class CustomLogoutView(LogoutView):
    next_page = reverse_lazy("accounts:login")

    def post(self, request, *args, **kwargs):
        messages.info(request, "You have been logged out.")
        return super().post(request, *args, **kwargs)


@login_required
def profile_view(request):
    profile = request.user.profile
    builds = Build.objects.filter(owner=request.user).prefetch_related("components")
    benchmarks = BenchmarkResult.objects.filter(author=request.user).select_related("build")
    return render(
        request,
        "accounts/profile.html",
        {
            "profile": profile,
            "builds": builds,
            "benchmarks": benchmarks,
        },
    )

@login_required
def profile_edit_view(request):
    profile = request.user.profile
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated.')
            return redirect('accounts:profile')
    else:
        form = ProfileForm(instance=profile)

    return render(request, 'accounts/profile_edit.html', {'form': form})
