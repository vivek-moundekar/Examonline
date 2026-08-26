from django.urls import path

from . import views

urlpatterns = [
    path('student/results/', views.my_results, name='my_results'),
]
