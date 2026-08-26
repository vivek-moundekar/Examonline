from django.urls import path
from . import views

urlpatterns = [
    path('counselling/history/', views.chat_history, name='counselling_history'),
    path('counselling/send/', views.send_message, name='counselling_send'),
    path('counselling/clear/', views.clear_chat, name='counselling_clear'),
]
