from django.db.models import Count
from django.shortcuts import render
from django.utils import timezone

from nominees.models import Election
from students.models import Student

from .models import VoterRecord


def results(request):
    """Turnout is always shown. Vote counts appear only after voting ends."""
    now = timezone.now()
    # Show the running election, otherwise the last finished one.
    election = Election.current()
    if election and election.starts_at > now:
        election = Election.objects.filter(ends_at__lte=now).order_by("-ends_at").first() or election

    context = {"election": election}
    if election:
        registered = Student.objects.filter(is_verified=True, is_staff=False).count()
        voted = VoterRecord.objects.filter(election=election).count()
        context.update(
            registered=registered,
            voted=voted,
            turnout=min(100, round(voted * 100 / registered)) if registered else 0,
        )
        if election.has_ended:
            ranking = list(
                election.nominees.select_related("campus")
                .annotate(votes=Count("ballots"))
                .order_by("-votes", "full_name")
            )
            total = sum(n.votes for n in ranking)
            top = ranking[0].votes if ranking else 0
            for nominee in ranking:
                nominee.percent = round(nominee.votes * 100 / total) if total else 0
            context.update(
                ranking=ranking,
                total=total,
                winners=[n for n in ranking if top and n.votes == top],
            )
    return render(request, "results/results.html", context)
