from django.contrib.auth.models import AbstractUser, UserManager
from django.core.validators import RegexValidator
from django.db import models

student_id_validator = RegexValidator(
    r"^[A-Za-z0-9/\-_.]+$", "Use letters, numbers and / - _ . only (no spaces)."
)


class Program(models.TextChoices):
    TVET = "tvet", "TVET"
    DEGREE = "degree", "Degree"


class Campus(models.Model):
    name = models.CharField(max_length=60, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "campuses"

    def __str__(self):
        return self.name


class StudentManager(UserManager):
    def get_by_natural_key(self, username):
        return self.get(username__iexact=username)


class Student(AbstractUser):
    """A login account. `username` holds the student ID."""

    username = models.CharField(
        "student ID", max_length=30, unique=True, validators=[student_id_validator]
    )
    full_name = models.CharField(max_length=120, blank=True)
    program = models.CharField(max_length=10, choices=Program.choices, blank=True)
    department = models.CharField(max_length=80, blank=True)
    campus = models.ForeignKey(Campus, on_delete=models.PROTECT, null=True, blank=True)
    is_verified = models.BooleanField(
        "approved to vote", default=False,
        help_text="Tick only after checking the student's ID card or the registrar list.",
    )

    objects = StudentManager()

    def save(self, *args, **kwargs):
        self.username = self.username.strip().upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.full_name or 'Staff'} ({self.username})"


class EligibleStudent(models.Model):
    """The registrar's list. A matching registration is approved automatically."""

    student_id = models.CharField(max_length=30, unique=True, validators=[student_id_validator])
    full_name = models.CharField(max_length=120)
    campus = models.ForeignKey(Campus, on_delete=models.PROTECT)

    def save(self, *args, **kwargs):
        self.student_id = self.student_id.strip().upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.full_name} ({self.student_id})"

    @classmethod
    def matches(cls, student_id, full_name, campus):
        def clean(text):
            return " ".join(text.split()).casefold()

        entry = cls.objects.filter(student_id=student_id.strip().upper(), campus=campus).first()
        return bool(entry) and clean(entry.full_name) == clean(full_name)
