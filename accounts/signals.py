from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.db.models.signals import post_save, post_migrate
from django.dispatch import receiver
from django.contrib.contenttypes.models import ContentType
from .models import Profile

User = get_user_model()


@receiver(post_save, sender=User)
def create_profile_for_user(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)


@receiver(post_migrate)
def ensure_default_groups(sender, **kwargs):
    if sender.name != "common":
        return

    moderators, _ = Group.objects.get_or_create(name="Moderators")
    contributors, _ = Group.objects.get_or_create(name="Contributors")

    domain_specs = [
        ("builds", "build", ("view", "add", "change", "delete")),
        ("components", "components", ("view", "add", "change", "delete")),
        ("tuning", "tuningprofile", ("view", "add", "change", "delete")),
        ("benchmarks", "benchmarkresult", ("view", "add", "change", "delete")),
        ("benchmarks", "workloadtag", ("view", "add", "change", "delete")),
        ("accounts", "profile", ("view", "add", "change", "delete")),
    ]

    mod_perms = []
    contrib_perms = []

    for app_label, model_name, actions in domain_specs:
        ct, _ = ContentType.objects.get_or_create(app_label=app_label, model=model_name)
        for action in actions:
            perm = Permission.objects.filter(
                content_type=ct,
                codename=f"{action}_{model_name}",
            ).first()
            if perm:
                mod_perms.append(perm)
                if model_name in ("build", "tuningprofile", "benchmarkresult") and action in ("view", "add", "change"):
                    contrib_perms.append(perm)
                elif model_name in ("components", "workloadtag", "profile") and action == "view":
                    contrib_perms.append(perm)

    moderators.permissions.set(mod_perms)
    contributors.permissions.set(contrib_perms)