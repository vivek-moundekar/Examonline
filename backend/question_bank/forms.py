from django import forms
from .models import Subject
from .models import Question

class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ['name', 'code']
        
class QuestionForm(forms.ModelForm):
    class Meta:
        model = Question
        fields = [
            'subject',
            'question_text',
            'option_a',
            'option_b',
            'option_c',
            'option_d',
            'correct_answer',
            'difficulty',
            'marks'
        ]


class AIQuestionUploadForm(forms.Form):

    DIFFICULTY_CHOICES = [
        ('Easy', 'Easy'),
        ('Medium', 'Medium'),
        ('Hard', 'Hard'),
    ]

    subject_name = forms.CharField(
        label="Subject",
        max_length=100,
        help_text="Existing subject name, or a new one to create it automatically."
    )

    source_file = forms.FileField(
        label="CSV or PDF File",
        help_text="Upload course material as a .csv or .pdf file. Claude will read it and write questions from it."
    )

    num_questions = forms.IntegerField(
        label="Number of Questions",
        min_value=1,
        max_value=20,
        initial=5
    )

    difficulty = forms.ChoiceField(
        label="Difficulty",
        choices=DIFFICULTY_CHOICES,
        initial='Medium',
        required=False
    )

    def clean_source_file(self):
        f = self.cleaned_data["source_file"]
        name = f.name.lower()

        if not (name.endswith(".csv") or name.endswith(".pdf")):
            raise forms.ValidationError("Please upload a .csv or .pdf file.")

        if f.size > 5 * 1024 * 1024:
            raise forms.ValidationError("File is too large (max 5MB).")

        return f