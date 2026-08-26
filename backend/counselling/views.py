import json

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST, require_GET
from django.shortcuts import get_object_or_404

from students.models import Student
from .models import ChatMessage
from .ai_chat import get_reply, AIChatError, HISTORY_LIMIT, MAX_MESSAGE_LENGTH


@login_required
@require_GET
def chat_history(request):

    student = get_object_or_404(Student, user=request.user)

    messages = ChatMessage.objects.filter(student=student).order_by('created_at')[:200]

    return JsonResponse({
        "messages": [{"role": m.role, "message": m.message} for m in messages]
    })


@login_required
@require_POST
def send_message(request):

    student = get_object_or_404(Student, user=request.user)

    try:
        data = json.loads(request.body.decode('utf-8'))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": "Invalid request."}, status=400)

    user_text = (data.get("message") or "").strip()

    if not user_text:
        return JsonResponse({"error": "Message cannot be empty."}, status=400)

    if len(user_text) > MAX_MESSAGE_LENGTH:
        return JsonResponse({"error": "That message is too long."}, status=400)

    ChatMessage.objects.create(student=student, role="user", message=user_text)

    recent = list(
        ChatMessage.objects.filter(student=student).order_by('-created_at')[:HISTORY_LIMIT]
    )
    recent.reverse()

    api_history = [{"role": m.role, "content": m.message} for m in recent]

    try:
        reply_text = get_reply(api_history)
    except AIChatError as e:
        return JsonResponse({"error": str(e)}, status=503)

    ChatMessage.objects.create(student=student, role="assistant", message=reply_text)

    return JsonResponse({"reply": reply_text})


@login_required
@require_POST
def clear_chat(request):

    student = get_object_or_404(Student, user=request.user)

    ChatMessage.objects.filter(student=student).delete()

    return JsonResponse({"status": "cleared"})
