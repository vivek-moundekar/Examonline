from django import forms
from .models import Exam

class ExamForm(forms.ModelForm):
    class Meta:
        model = Exam
        fields = [
            'title',
            'subject',
            'duration',
            'exam_date',
            'questions',
            'is_published'
        ]

        widgets = {
            'exam_date': forms.DateInput(
                attrs={'type': 'date'},
                format='%Y-%m-%d'
            ),
            'questions': forms.CheckboxSelectMultiple(),
        }