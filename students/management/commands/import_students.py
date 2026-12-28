import csv

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from students.models import Campus, EligibleStudent


class Command(BaseCommand):
    help = "Import the registrar list from a CSV with columns: student_id,full_name,campus"

    def add_arguments(self, parser):
        parser.add_argument("csv_file")

    @transaction.atomic
    def handle(self, *args, **options):
        campuses = {c.name.casefold(): c for c in Campus.objects.all()}
        count = 0
        with open(options["csv_file"], newline="", encoding="utf-8-sig") as handle:
            for line, row in enumerate(csv.DictReader(handle), start=2):
                try:
                    student_id = row["student_id"].strip().upper()
                    name = row["full_name"].strip()
                    campus = campuses[row["campus"].strip().casefold()]
                except (KeyError, AttributeError):
                    raise CommandError(f"Line {line}: missing column or unknown campus. Nothing was imported.")
                EligibleStudent.objects.update_or_create(
                    student_id=student_id, defaults={"full_name": name, "campus": campus}
                )
                count += 1
        self.stdout.write(self.style.SUCCESS(f"Imported {count} students."))
