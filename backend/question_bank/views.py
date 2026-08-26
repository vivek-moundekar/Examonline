from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages

from .models import Subject, Question
from .forms import SubjectForm, QuestionForm, AIQuestionUploadForm
from .ai_generator import process_uploaded_file, AIGenerationError


@login_required
def subjects(request):
    subjects = Subject.objects.all()

    return render(
        request,
        "teacher/subjects.html",
        {"subjects": subjects}
    )


@login_required
def add_subject(request):

    if request.method == "POST":

        form = SubjectForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("subjects")

    else:
        form = SubjectForm()

    return render(
        request,
        "teacher/add_subject.html",
        {
            "form": form
        }
    )


@login_required
def question_list(request):

    questions = Question.objects.select_related("subject").all()

    return render(
        request,
        "teacher/question_list.html",
        {
            "questions": questions
        }
    )


@login_required
def add_question(request):

    if request.method == "POST":

        form = QuestionForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("question_list")

    else:
        form = QuestionForm()

    return render(
        request,
        "teacher/add_question.html",
        {
            "form": form
        }
    )


@login_required
def upload_csv(request):

    if request.method == "POST":

        form = AIQuestionUploadForm(request.POST, request.FILES)

        if form.is_valid():

            try:
                created_count, errors = process_uploaded_file(
                    uploaded_file=form.cleaned_data["source_file"],
                    subject_name=form.cleaned_data["subject_name"],
                    num_questions=form.cleaned_data["num_questions"],
                    difficulty=form.cleaned_data.get("difficulty") or "Medium",
                )
            except AIGenerationError as e:
                messages.error(request, str(e))
                return redirect("upload_csv")

            if created_count:
                messages.success(
                    request,
                    f"AI generated and saved {created_count} question(s)."
                )

            for err in errors:
                messages.warning(request, err)

            if created_count == 0 and not errors:
                messages.warning(request, "No questions were generated from that file.")

            return redirect("question_list")

    else:
        form = AIQuestionUploadForm()

    return render(
        request,
        "teacher/upload_csv.html",
        {"form": form}
    )