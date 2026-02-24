import requests
from django.conf import settings
import json


def evaluate_interview_answer(question, answer):

    url = "https://api.groq.com/openai/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {settings.GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    prompt = f"""
You are a professional technical interviewer.

Evaluate the following interview answer.

Question:
{question}

Answer:
{answer}

Return ONLY valid JSON in this format:

{{
    "score": number_between_0_and_10,
    "feedback": "short feedback",
    "improvement": "how to improve"
}}
"""

    data = {
        "model": "llama-3.1-8b-instant",
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }

    response = requests.post(url, headers=headers, json=data, timeout=20)
    result = response.json()

    if "choices" not in result:
        return None

    content = result["choices"][0]["message"]["content"]

    try:
        parsed = json.loads(content)
        return parsed
    except:
        return None