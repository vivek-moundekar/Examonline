from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import HttpResponseForbidden
from .models import Exam
from .forms import ExamForm
from teachers.models import Teacher
from students.models import Student
from results.models import Result


# ===========================
# Teacher Section
# ===========================

@login_required
def exam_list(request):
    exams = Exam.objects.all()
    return render(request, "teacher/exam_list.html", {"exams": exams})


@login_required
def create_exam(request):

    teacher = get_object_or_404(Teacher, user=request.user)

    if request.method == "POST":

        form = ExamForm(request.POST)

        if form.is_valid():

            exam = form.save(commit=False)
            exam.teacher = teacher
            exam.save()

            form.save_m2m()

            return redirect("exam_list")

    else:
        form = ExamForm()

    return render(request, "teacher/create_exam.html", {"form": form})


# ===========================
# Student Section
# ===========================

@login_required
def available_exams(request):

    exams = Exam.objects.filter(is_published=True)

    return render(
        request,
        "student/available_exams.html",
        {"exams": exams}
    )


@login_required
def start_exam(request, exam_id):

    student = get_object_or_404(Student, user=request.user)
    exam = get_object_or_404(Exam, id=exam_id, is_published=True)

    # Prevent retaking an exam that's already been submitted
    existing_result = Result.objects.filter(student=student, exam=exam).first()
    if existing_result:
        messages.info(request, "You have already submitted this exam.")
        return redirect("view_result", existing_result.id)

    if request.method == "POST":

        total_marks = 0
        obtained_marks = 0

        questions = exam.questions.all()

        for question in questions:

            total_marks += question.marks

            selected_answer = request.POST.get(str(question.id), "").strip().upper()
            correct_answer = (question.correct_answer or "").strip().upper()

            if selected_answer and selected_answer == correct_answer:
                obtained_marks += question.marks

        percentage = 0

        if total_marks > 0:
            percentage = (obtained_marks / total_marks) * 100

        result = Result.objects.create(
            student=student,
            exam=exam,
            score=obtained_marks,
            percentage=percentage
        )

        return redirect("view_result", result.id)

    return render(
        request,
        "student/start_exam.html",
        {"exam": exam}
    )


# ===========================
# Result
# ===========================

@login_required
def view_result(request, result_id):

    result = get_object_or_404(Result, id=result_id)

    # Only the student who took the exam (or a teacher) may view the result
    is_owner = hasattr(request.user, "student") and result.student.user_id == request.user.id
    is_teacher = hasattr(request.user, "teacher")

    if not (is_owner or is_teacher):
        return HttpResponseForbidden("You are not allowed to view this result.")

    return render(
        request,
        "student/result.html",
        {"result": result}
    )