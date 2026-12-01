from django.db import migrations


def create_default_groups(apps, schema_editor):
    Group = apps.get_model("auth", "Group")
    Permission = apps.get_model("auth", "Permission")
    ContentType = apps.get_model("contenttypes", "ContentType")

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


def delete_default_groups(apps, schema_editor):
    Group = apps.get_model("auth", "Group")
    Group.objects.filter(name__in=["Moderators", "Contributors"]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0001_initial"),
        ("builds", "0001_initial"),
        ("components", "0001_initial"),
        ("tuning", "0001_initial"),
        ("benchmarks", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(create_default_groups, delete_default_groups),
    ]