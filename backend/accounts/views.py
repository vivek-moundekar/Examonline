from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from students.models import Student
from teachers.models import Teacher


def register_view(request):

    if request.method == "POST":

        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        role = request.POST.get('role')

        if User.objects.filter(username=username).exists():
            messages.error(request, "That username is already taken.")
            return render(request, "register.html")

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        if role == "Student":
            semester_raw = request.POST.get('semester', '').strip()
            try:
                semester = int(semester_raw)
            except ValueError:
                semester = 1

            Student.objects.create(
                user=user,
                enrollment_no=request.POST.get('enrollment_no', '').strip() or f"ENR{user.id:05d}",
                course=request.POST.get('course', '').strip() or "Undeclared",
                semester=semester,
                phone=request.POST.get('phone', '').strip()
            )

        else:
            Teacher.objects.create(
                user=user,
                department=request.POST.get('department', '').strip(),
                qualification=request.POST.get('qualification', '').strip(),
                phone=request.POST.get('phone', '').strip()
            )

        messages.success(request, "Account created successfully. Please log in.")
        return redirect('login')

    return render(request, "register.html")


def login_view(request):

    if request.method == "POST":

        username = request.POST["username"]
        password = request.POST["password"]

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            if Student.objects.filter(user=user).exists():
                return redirect("student_dashboard")

            elif Teacher.objects.filter(user=user).exists():
                return redirect("teacher_dashboard")

            else:
                return redirect("/admin/")

        messages.error(request, "Invalid username or password.")

    return render(request, "login.html")


@login_required
def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out.")
    return redirect("home")
