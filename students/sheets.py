"""Copy students and nominees to Google Sheets. The database stays the real record."""
import json
import logging
from urllib.request import Request, urlopen

from django.conf import settings
from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from nominees.models import Nominee

from .models import Student

logger = logging.getLogger(__name__)


def send(tab, row):
    if not (settings.SHEETS_WEBHOOK_URL and settings.SHEETS_SECRET):
        return
    body = json.dumps({"secret": settings.SHEETS_SECRET, "tab": tab, "row": row}).encode()
    request = Request(settings.SHEETS_WEBHOOK_URL, data=body,
                      headers={"Content-Type": "application/json"})
    try:
        with urlopen(request, timeout=5) as response:
            if response.read().strip() != b"ok":
                logger.warning("Google Sheet refused a %s row", tab)
    except OSError:
        # A slow or missing internet connection must not stop registration.
        logger.warning("Could not reach the Google Sheet", exc_info=True)


@receiver(post_save, sender=Student)
def copy_student(sender, instance, update_fields=None, **kwargs):
    # Logging in only updates last_login, and staff accounts are not students.
    if instance.is_staff or (update_fields and set(update_fields) == {"last_login"}):
        return
    row = [instance.username, instance.full_name, instance.get_program_display(),
           instance.department, str(instance.campus or ""),
           "yes" if instance.is_verified else "no"]  # never the password
    transaction.on_commit(lambda: send("Students", row))


@receiver(post_save, sender=Nominee)
def copy_nominee(sender, instance, **kwargs):
    row = [str(instance.pk), instance.full_name, str(instance.campus),
           instance.get_program_display(), instance.department, instance.qualities]
    transaction.on_commit(lambda: send("Nominees", row))
