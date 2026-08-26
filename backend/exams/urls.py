from django.urls import path
from . import views

urlpatterns = [

    path('teacher/exams/', views.exam_list, name='exam_list'),
    path('teacher/exams/create/', views.create_exam, name='create_exam'),
    path('student/exams/', views.available_exams, name='available_exams'),
    path('student/exam/<int:exam_id>/', views.start_exam, name='start_exam'),
    path("student/result/<int:result_id>/", views.view_result, name="view_result"),
]