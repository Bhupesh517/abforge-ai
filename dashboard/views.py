from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from skills.models import SkillSet

@login_required
def dashboard_view(request):
    skillsets = SkillSet.objects.filter(user=request.user)

    return render(request, "dashboard/dashboard.html", {
        "skillsets": skillsets
    })


from resume_app.models import AIUsage
from django.utils import timezone
from django.conf import settings


def dashboard(request):
    today = timezone.now().date()

    usage = AIUsage.objects.filter(user=request.user, date=today).first()

    calls_used = usage.call_count if usage else 0
    remaining_calls = settings.MAX_DAILY_CALLS_PER_USER - calls_used

    return render(request, "dashboard/home.html", {
        "remaining_calls": remaining_calls
    })



@login_required
def dashboard_view(request):
    print("USER:", request.user)
    return render(request, "dashboard/dashboard.html")