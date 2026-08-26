from django.db import models
from teachers.models import Teacher
from question_bank.models import Subject, Question

class Exam(models.Model):
    title = models.CharField(max_length=200)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)

    duration = models.IntegerField(help_text="Minutes")
    exam_date = models.DateField()

    questions = models.ManyToManyField(Question)

    is_published = models.BooleanField(default=False)

    def __str__(self):
        return self.title