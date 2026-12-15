from django.contrib.auth.models import Group, Permission
from django.db.models.signals import post_migrate
from django.dispatch import receiver

ROLE_PERMISSIONS = {
    'Artists': ['add_artist', 'change_artist', 'delete_artist', 'view_booking', 'change_booking'],
    'Clients': ['add_booking', 'change_booking', 'delete_booking', 'view_booking', 'add_review', 'change_review', 'delete_review'],
}

@receiver(post_migrate)
def setup_roles(sender, **kwargs):
    if sender.label != 'accounts':
        return
    # Permissions may be created by later post_migrate receivers; create them first.
    from django.apps import apps
    from django.contrib.auth.management import create_permissions
    for config in apps.get_app_configs():
        create_permissions(config, verbosity=0)
    for name, codes in ROLE_PERMISSIONS.items():
        group, _ = Group.objects.get_or_create(name=name)
        group.permissions.set(Permission.objects.filter(codename__in=codes, content_type__app_label__in=['artists', 'bookings', 'reviews']))
