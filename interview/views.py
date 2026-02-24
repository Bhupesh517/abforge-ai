from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import InterviewSession, InterviewQuestion
from .ai_engine import evaluate_interview_answer


@login_required
def start_interview(request):
    session = InterviewSession.objects.create(user=request.user)

    # Temporary static questions (AI comes tomorrow)
    questions = [
        "Tell me about yourself.",
        "What are your strengths?",
        "Describe a challenging project you worked on."
    ]

    for q in questions:
        InterviewQuestion.objects.create(session=session, question_text=q)

    return redirect("take_interview", session_id=session.id)


@login_required
def take_interview(request, session_id):
    session = InterviewSession.objects.get(id=session_id, user=request.user)
    questions = session.questions.all()

    # ONLY run scoring logic when POST
    if request.method == "POST":
        total_score = 0

        for q in questions:
            answer = request.POST.get(f"answer_{q.id}")
            q.user_answer = answer

            ai_result = evaluate_interview_answer(q.question_text, answer)

            if ai_result:
                q.score = ai_result.get("score", 0)
                q.ai_feedback = (
                    f"Feedback: {ai_result.get('feedback')}\n"
                    f"Improvement: {ai_result.get('improvement')}"
                )
            else:
                q.score = 5
                q.ai_feedback = "AI evaluation failed."

            total_score += q.score
            q.save()

        session.score = total_score
        session.is_completed = True
        session.save()

        return redirect("interview_result", session_id=session.id)

    # GET request just renders page
    return render(request, "interview/take.html", {
        "session": session,
        "questions": questions
    })



@login_required
def interview_result(request, session_id):
    session = InterviewSession.objects.get(id=session_id, user=request.user)
    questions = session.questions.all()

    # Initialize category scores
    technical = 0
    communication = 0
    problem_solving = 0
    confidence = 0
    clarity = 0

    count = questions.count()

    if count > 0:
        for i, q in enumerate(questions):
            if i == 0:
                technical += q.score
            elif i == 1:
                problem_solving += q.score
            elif i == 2:
                communication += q.score

        # Normalize to 100 scale
        technical = min(technical * 10, 100)
        problem_solving = min(problem_solving * 10, 100)
        communication = min(communication * 10, 100)

        # Fake logic for demo
        confidence = min(session.score * 3, 100)
        clarity = min(session.score * 2, 100)

    radar_data = [
        technical,
        problem_solving,
        communication,
        confidence,
        clarity
    ]

    return render(request, "interview/result.html", {
        "session": session,
        "questions": questions,
        "radar_data": radar_data
    })

from .ai_engine import evaluate_interview_answer