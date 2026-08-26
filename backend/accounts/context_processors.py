def user_role(request):
    """
    Makes `is_teacher` / `is_student` available in every template so
    base.html can show the correct navigation for the logged-in user.
    """
    is_teacher = False
    is_student = False

    if request.user.is_authenticated:
        is_teacher = hasattr(request.user, 'teacher')
        is_student = hasattr(request.user, 'student')

    return {
        'is_teacher': is_teacher,
        'is_student': is_student,
    }
