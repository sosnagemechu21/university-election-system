from django.shortcuts import render

from .models import Election


def home(request):
    election = Election.current()
    nominees = election.nominees.select_related("campus") if election else []
    return render(request, "nominees/home.html", {"election": election, "nominees": nominees})
