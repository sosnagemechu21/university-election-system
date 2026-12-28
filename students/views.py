from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.core.cache import cache
from django.db import IntegrityError, transaction
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from nominees.models import Election, Nominee
from results.models import Ballot, VoterRecord

from .forms import LoginForm, RegisterForm

MAX_TRIES = 5
LOCK_SECONDS = 15 * 60


class StudentLoginView(LoginView):
    """Login with a limit on wrong passwords."""

    template_name = "students/login.html"
    authentication_form = LoginForm

    def _key(self):
        student_id = self.request.POST.get("username", "").strip().upper()[:30]
        return f"login:{self.request.META.get('REMOTE_ADDR')}:{student_id}"

    def post(self, request, *args, **kwargs):
        if cache.get(self._key(), 0) >= MAX_TRIES:
            messages.error(request, "Too many wrong tries. Please wait 15 minutes.")
            return redirect("students:login")
        return super().post(request, *args, **kwargs)

    def form_valid(self, form):
        cache.delete(self._key())
        return super().form_valid(form)

    def form_invalid(self, form):
        cache.set(self._key(), cache.get(self._key(), 0) + 1, LOCK_SECONDS)
        return super().form_invalid(form)


@require_http_methods(["GET", "POST"])
def register(request):
    if request.user.is_authenticated:
        return redirect("students:vote")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        student = form.save()
        login(request, student)
        messages.success(request, f"Welcome, {student.full_name}!")
        return redirect("students:vote")
    return render(request, "students/register.html", {"form": form})


def greeting(hour):
    if 5 <= hour < 12:
        return "Good morning"
    if 12 <= hour < 17:
        return "Good afternoon"
    return "Good evening"


@login_required
@require_http_methods(["GET", "POST"])
def vote(request):
    student = request.user
    election = Election.current()
    voted = bool(election) and VoterRecord.objects.filter(election=election, student=student).exists()
    nominees = election.nominees.select_related("campus") if election else Nominee.objects.none()
    can_vote = bool(election) and election.is_open and student.is_verified and not voted

    if request.method == "POST":
        choice = request.POST.get("nominee", "")
        nominee = nominees.filter(pk=choice).first() if choice.isdigit() else None
        if not can_vote:
            messages.error(request, "You cannot vote right now.")
        elif nominee is None:
            messages.error(request, "Please choose one nominee.")
        else:
            try:
                # Both rows are saved together or not at all.
                with transaction.atomic():
                    VoterRecord.objects.create(election=election, student=student)
                    Ballot.objects.create(election=election, nominee=nominee)
            except IntegrityError:
                messages.error(request, "Your vote was already counted.")
            else:
                messages.success(request, "Your vote is in. Thank you!", extra_tags="celebrate")
        return redirect("students:vote")

    return render(request, "students/vote.html", {
        "greeting": greeting(timezone.localtime().hour),
        "election": election, "nominees": nominees, "voted": voted, "can_vote": can_vote,
    })
