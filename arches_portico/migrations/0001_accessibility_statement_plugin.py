from django.db import migrations
from arches.app.utils.permission_backend import assign_perm, remove_perm
from django.contrib.auth.models import Group
from django.core.cache import caches


def add_accessibility_plugin(apps, schema_editor):

    Plugin = apps.get_model("models", "Plugin")

    if not Plugin.objects.filter(pk="8688eaf9-3605-4384-823c-d01c0d210f82").exists():
        Plugin.objects.update_or_create(
            pluginid="8688eaf9-3605-4384-823c-d01c0d210f82",
            name={"en": "Accessibility Plugin"},
            icon="fa fa-universal-access",
            component="views/components/plugins/accessibility",
            componentname="accessibility",
            config={
                "show": True,
                "description": {"en": None},
                "i18n_properties": ["description"],
            },
            slug="accessibility",
            sortorder=0,
        )

    guest_group = Group.objects.get(name="Guest")

    accessibility_plugin = Plugin.objects.get(pk="8688eaf9-3605-4384-823c-d01c0d210f82")

    assign_perm("view_plugin", guest_group, accessibility_plugin)


def remove_accessibility_plugin(apps, schema_editor):

    Plugin = apps.get_model("models", "Plugin")
    guest_group = Group.objects.get(name="Guest")

    accessibility_plugin = Plugin.objects.get(pk="8688eaf9-3605-4384-823c-d01c0d210f82")

    remove_perm("view_plugin", guest_group, accessibility_plugin)

    user_permission_cache = caches["user_permission"]
    if user_permission_cache:
        user_permission_cache.clear()


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("models", "11499_add_editlog_resourceinstance_idx"),
        ("guardian", "0002_generic_permissions_index"),
    ]

    operations = [
        migrations.RunPython(
            add_accessibility_plugin,
            remove_accessibility_plugin,
        ),
    ]
