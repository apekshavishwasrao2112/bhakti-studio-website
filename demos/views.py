from django.shortcuts import render
from .models import Demo


def _demos(language, category=None):
    demos = Demo.objects.filter(language=language)
    return demos.filter(category=category) if category else demos


def election(request):
    demos = list(_demos("marathi", "election")) + list(_demos("marathi", "general"))
    return render(request, "election.html", {"database_demos": demos})


def campaign(request):
    return render(request, "campaign.html", {"database_demos": _demos("marathi", "campaign")})


def loudspeaker(request):
    return render(request, "loudspeaker.html", {"database_demos": _demos("marathi", "loudspeaker")})


def production(request):
    return render(request, "production.html", {"database_demos": _demos("marathi", "production")})


def events(request):
    return render(request, "events.html", {"database_demos": _demos("marathi", "events")})


def dialogue(request):
    return render(request, "dialouge.html", {"database_demos": _demos("marathi", "dialogue")})


def social(request):
    return render(request, "socialMedia.html", {"database_demos": _demos("marathi", "social")})


def hindi(request):
    return render(request, "hindi_demos.html", {"database_demos": _demos("hindi")})
