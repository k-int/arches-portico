from django.contrib.auth.models import Group
from django.core.cache import caches
from django.db import migrations

from arches.app.utils.permission_backend import assign_perm, remove_perm


def add_accessibility_statement_permission(apps, schema_editor):
    Plugin = apps.get_model("models", "Plugin")

    guest_group = Group.objects.get(name="Guest")
    accessibility_plugin = Plugin.objects.get(slug="accessibility")

    assign_perm("view_plugin", guest_group, accessibility_plugin)

    caches["user_permission"].clear()


def remove_accessibility_statement_permission(apps, schema_editor):
    Plugin = apps.get_model("models", "Plugin")

    guest_group = Group.objects.get(name="Guest")
    accessibility_plugin = Plugin.objects.get(slug="accessibility")

    remove_perm("view_plugin", guest_group, accessibility_plugin)

    caches["user_permission"].clear()


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("arches_her", "0001_initial"),
        ("guardian", "0002_generic_permissions_index"),
    ]

    operations = [
        migrations.RunPython(
            add_accessibility_statement_permission,
            remove_accessibility_statement_permission,
        ),
    ]
