from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Skill, SkillCategory, SkillSet


@login_required
def select_skills(request):
    categories = SkillCategory.objects.all()

    if request.method == "POST":
        selected_skills = request.POST.getlist("skills")
        skillset_name = request.POST.get("skillset_name")

        # Make all previous sets inactive
        SkillSet.objects.filter(user=request.user).update(is_active=False)

        # Create new active skillset
        skillset = SkillSet.objects.create(
            user=request.user,
            name=skillset_name,
            is_active=True
        )

        skills = Skill.objects.filter(id__in=selected_skills)
        skillset.skills.set(skills)

        return redirect("dashboard")

    return render(request, "skills/select_skills.html", {
        "categories": categories
    })