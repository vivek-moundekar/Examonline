from django.urls import path
from . import views

urlpatterns = [

    path('subjects/', views.subjects, name='subjects'),
    path('subjects/add/', views.add_subject, name='add_subject'),
    path('questions/', views.question_list, name='question_list'),
    path('questions/add/', views.add_question, name='add_question'),
    path('questions/upload-csv/', views.upload_csv, name='upload_csv'),
]