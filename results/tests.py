from datetime import timedelta

from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from nominees.models import Election, Nominee
from students.models import Campus, EligibleStudent, Student

from .models import Ballot, VoterRecord


@override_settings(SECURE_SSL_REDIRECT=False)
class ElectionFlowTests(TestCase):
    def setUp(self):
        self.campus = Campus.objects.get(name="Kality")
        now = timezone.now()
        self.election = Election.objects.create(
            starts_at=now - timedelta(days=1), ends_at=now + timedelta(days=1)
        )
        self.nominee = Nominee.objects.create(
            election=self.election, campus=self.campus, full_name="Test Nominee",
            program="degree", department="CS", photo="nominees/test.png", qualities="Honest",
        )

    def make_student(self, verified=True):
        return Student.objects.create_user(
            username="ad/1/19", password="Sunny-Coffee-42", full_name="Abebe Kebede",
            campus=self.campus, is_verified=verified,
        )

    def cast(self):
        return self.client.post(reverse("students:vote"), {"nominee": self.nominee.pk})

    def test_student_votes_only_once(self):
        self.client.force_login(self.make_student())
        self.cast()
        self.cast()
        self.assertEqual(Ballot.objects.count(), 1)
        self.assertEqual(VoterRecord.objects.count(), 1)

    def test_unapproved_student_cannot_vote(self):
        self.client.force_login(self.make_student(verified=False))
        self.cast()
        self.assertEqual(Ballot.objects.count(), 0)

    def test_registrar_list_approves_registration(self):
        EligibleStudent.objects.create(student_id="AD/2/19", full_name="Sara Ali", campus=self.campus)
        self.client.post(reverse("students:register"), {
            "full_name": "sara  ali", "username": "ad/2/19", "program": "tvet",
            "department": "IT", "campus": self.campus.pk,
            "password1": "Sunny-Coffee-42", "password2": "Sunny-Coffee-42",
        })
        self.assertTrue(Student.objects.get(username="AD/2/19").is_verified)

    def test_counts_hidden_until_the_end(self):
        response = self.client.get(reverse("results:results"))
        self.assertNotIn("ranking", response.context)
        Election.objects.filter(pk=self.election.pk).update(ends_at=timezone.now())
        response = self.client.get(reverse("results:results"))
        self.assertIn("ranking", response.context)
