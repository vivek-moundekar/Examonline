from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from question_bank.models import Subject, Question
from exams.models import Exam
from students.models import Student
from results.models import Result


@login_required
def dashboard(request):
    context = {
        "subject_count": Subject.objects.count(),
        "question_count": Question.objects.count(),
        "exam_count": Exam.objects.count(),
        "student_count": Student.objects.count(),
        "result_count": Result.objects.count(),

        # Recent Data
        "recent_exams": Exam.objects.order_by("-id")[:5],
        "recent_results": Result.objects.order_by("-id")[:5],
    }

    return render(request, "teacher/dashboard.html", context)