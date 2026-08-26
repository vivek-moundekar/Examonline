from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404

from students.models import Student
from .models import Result


@login_required
def my_results(request):

    student = get_object_or_404(Student, user=request.user)

    results = Result.objects.filter(student=student).select_related("exam").order_by("-submitted_at")

    return render(
        request,
        "student/my_results.html",
        {"results": results}
    )
