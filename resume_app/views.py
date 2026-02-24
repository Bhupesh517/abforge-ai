from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.conf import settings
from .models import Resume
from .utils import extract_text_from_file
from .ai_engine import call_ai_resume_analysis
from accounts.models import UserSubscription
import os
import json


# =========================================
# UPLOAD RESUME
# =========================================

@login_required
def upload_resume(request):
    if request.method == "POST":
        resume_file = request.FILES.get("resume")

        resume = Resume.objects.create(
            user=request.user,
            file=resume_file
        )

        # Extract text
        file_path = os.path.join(settings.MEDIA_ROOT, resume.file.name)
        extracted_text = extract_text_from_file(file_path)

        resume.extracted_text = extracted_text
        resume.is_processed = True
        resume.save()

        return redirect("dashboard")

    return render(request, "resume_app/upload.html")


# =========================================
# ANALYZE RESUME
# =========================================

@login_required
def analyze_resume(request):

    resume = request.user.resume_set.last()

    if not resume:
        return render(request, "resume_app/analyze.html", {
            "error": "No resume found."
        })

    # 🔹 Get user subscription
    subscription = UserSubscription.objects.get(user=request.user)

    # 🔹 If already analyzed → reuse
    if resume.ai_analysis:
        try:
            parsed_data = json.loads(resume.ai_analysis)
        except:
            parsed_data = {}
    else:
        result = call_ai_resume_analysis(request.user, resume.extracted_text)

        if isinstance(result, dict) and "error" in result:
            return render(request, "resume_app/analyze.html", {
                "error": result["error"]
            })

        try:
            parsed_data = json.loads(result)
            resume.ai_analysis = result
            resume.save()
        except:
            return render(request, "resume_app/analyze.html", {
                "error": "AI returned invalid JSON."
            })

    # 🔹 Extract values safely
    score = parsed_data.get("score", 0)
    strengths = parsed_data.get("strengths", [])
    weaknesses = parsed_data.get("weaknesses", [])
    suggestions = parsed_data.get("suggestions", [])

    # 🔹 FREE PLAN LIMIT
    if subscription.plan == "free":
        if score > 70:
            score = 70

    # 🔹 Radar Data
    technical = min(score + 5, 100)
    experience = max(score - 10, 40)
    projects = min(score + 3, 100)
    communication = max(score - 5, 50)
    quality = score

    radar_data = [
        technical,
        experience,
        projects,
        communication,
        quality
    ]

    return render(request, "resume_app/analyze.html", {
        "score": score,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "suggestions": suggestions,
        "radar_data": radar_data,
         "plan": subscription.plan,   # ✅ ADD THIS

    })