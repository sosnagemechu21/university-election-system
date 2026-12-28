from django.apps import AppConfig
from django.db.models.signals import post_migrate

CAMPUSES = ["Megenagna", "Olympia", "Meskel", "Bishoftu", "Kality", "Misrak", "Mekanisa"]


def add_campuses(sender, **kwargs):
    """Fill the campus list the first time the database is created."""
    from .models import Campus

    if not Campus.objects.exists():
        Campus.objects.bulk_create([Campus(name=name) for name in CAMPUSES])


class StudentsConfig(AppConfig):
    name = "students"
    verbose_name = "Students"

    def ready(self):
        post_migrate.connect(add_campuses, sender=self)
        from . import sheets  # noqa: F401  (connects the Google Sheet copy)
