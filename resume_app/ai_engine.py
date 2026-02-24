from django.conf import settings
from django.utils import timezone
from django.db import models
from .models import AIUsage
import requests
import time


def call_ai_resume_analysis(user, resume_text):

    DAILY_LIMIT = settings.MAX_DAILY_CALLS_PER_USER
    GLOBAL_LIMIT = settings.GLOBAL_DAILY_CAP

    today = timezone.now().date()

    usage, created = AIUsage.objects.get_or_create(
        user=user,
        date=today
    )

    # DAILY LIMIT CHECK
    if usage.call_count >= DAILY_LIMIT:
        return {"error": "Daily AI limit reached (10 per day)."}

    # GLOBAL LIMIT CHECK
    global_calls = AIUsage.objects.filter(date=today).aggregate(
        total=models.Sum("call_count")
    )["total"] or 0

    if global_calls >= GLOBAL_LIMIT:
        return {"error": "Global daily AI limit reached."}

    # GROQ API CALL
    url = "https://api.groq.com/openai/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {settings.GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    prompt = f"""
You are a professional resume reviewer.

Analyze this resume carefully and return ONLY valid JSON.

Format:

{{
  "score": number between 0-100,
  "strengths": ["point1", "point2"],
  "weaknesses": ["point1", "point2"],
  "suggestions": ["point1", "point2"]
}}

Resume:
{resume_text}

Return only JSON. No explanation text.
"""

    data = {
        "model": "llama-3.1-8b-instant",
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }

    try:
        start_time = time.time()

        response = requests.post(url, headers=headers, json=data, timeout=20)

        print("AI TIME:", round(time.time() - start_time, 2), "seconds")

        result = response.json()

        if "choices" not in result:
            return {"error": "Groq failed", "details": result}

        output = result["choices"][0]["message"]["content"]

        # INCREMENT CALL COUNT
        usage.call_count += 1
        usage.save()

        return output

    except Exception as e:
        return {"error": str(e)}