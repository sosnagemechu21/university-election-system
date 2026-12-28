from datetime import timedelta

from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils import timezone

from students.models import Campus, Program

MIN_LENGTH = timedelta(days=2)
MAX_LENGTH = timedelta(days=3)
video_types = FileExtensionValidator(["mp4", "webm"])


class Election(models.Model):
    title = models.CharField(max_length=120, default="Student Union President Election")
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField(help_text="Voting stays open for 2 to 3 days.")
    intro_video = models.FileField(
        upload_to="videos/", blank=True, validators=[video_types],
        help_text="Optional theme video for the home page (mp4 or webm).",
    )

    class Meta:
        ordering = ["-starts_at"]

    def __str__(self):
        return self.title

    def clean(self):
        if not (self.starts_at and self.ends_at):
            return
        if not MIN_LENGTH <= self.ends_at - self.starts_at <= MAX_LENGTH:
            raise ValidationError("Voting must last between 2 and 3 days.")
        overlapping = Election.objects.exclude(pk=self.pk).filter(
            starts_at__lt=self.ends_at, ends_at__gt=self.starts_at
        )
        if overlapping.exists():
            raise ValidationError("These dates overlap another election.")

    @property
    def is_open(self):
        return self.starts_at <= timezone.now() < self.ends_at

    @property
    def has_ended(self):
        return timezone.now() >= self.ends_at

    @property
    def has_votes(self):
        return bool(self.pk) and self.ballots.exists()

    @classmethod
    def current(cls):
        """The open election, else the next one, else the last one that ended."""
        now = timezone.now()
        return (
            cls.objects.filter(starts_at__lte=now, ends_at__gt=now).first()
            or cls.objects.filter(starts_at__gt=now).order_by("starts_at").first()
            or cls.objects.filter(ends_at__lte=now).order_by("-ends_at").first()
        )


class Nominee(models.Model):
    election = models.ForeignKey(Election, on_delete=models.CASCADE, related_name="nominees")
    campus = models.ForeignKey(Campus, on_delete=models.PROTECT)
    full_name = models.CharField(max_length=120)
    program = models.CharField(max_length=10, choices=Program.choices)
    department = models.CharField(max_length=80)
    photo = models.ImageField(upload_to="nominees/")
    qualities = models.TextField(help_text="One quality per line, e.g. 'Good listener'.")
    message = models.TextField("message to students", blank=True, max_length=600)
    video = models.FileField(upload_to="videos/", blank=True, validators=[video_types])

    class Meta:
        ordering = ["campus__name"]
        constraints = [
            models.UniqueConstraint(
                fields=["election", "campus"], name="one_nominee_per_campus",
                violation_error_message="This campus already has a nominee in this election.",
            )
        ]

    def __str__(self):
        return f"{self.full_name} ({self.campus})"

    @property
    def quality_list(self):
        return [line.strip() for line in self.qualities.splitlines() if line.strip()]
