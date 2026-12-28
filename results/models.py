import uuid

from django.conf import settings
from django.db import models


class VoterRecord(models.Model):
    """WHO has voted (not for whom)."""

    election = models.ForeignKey("nominees.Election", on_delete=models.PROTECT)
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["election", "student"], name="one_vote_per_student")
        ]


class Ballot(models.Model):
    """WHAT was voted. No student and no time, so votes stay secret."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    election = models.ForeignKey("nominees.Election", on_delete=models.PROTECT, related_name="ballots")
    nominee = models.ForeignKey("nominees.Nominee", on_delete=models.PROTECT, related_name="ballots")
