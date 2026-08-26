from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404

from exams.models import Exam
from results.models import Result
from .models import Student


@login_required
def dashboard(request):

    student = get_object_or_404(Student, user=request.user)

    completed_exam_ids = Result.objects.filter(student=student).values_list("exam_id", flat=True)

    available_exams = Exam.objects.filter(is_published=True).exclude(id__in=completed_exam_ids)
    recent_results = Result.objects.filter(student=student).select_related("exam").order_by("-submitted_at")[:5]

    context = {
        "student": student,
        "available_count": available_exams.count(),
        "completed_count": Result.objects.filter(student=student).count(),
        "available_exams": available_exams[:5],
        "recent_results": recent_results,
    }

    return render(request, "student/dashboard.html", context)