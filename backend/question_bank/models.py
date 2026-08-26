from django.db import models

class Subject(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)

    def __str__(self):
        return self.name
    
class Question(models.Model):

    DIFFICULTY = [
        ('Easy', 'Easy'),
        ('Medium', 'Medium'),
        ('Hard', 'Hard'),
    ]

    ANSWER_CHOICES = [
        ('A', 'Option A'),
        ('B', 'Option B'),
        ('C', 'Option C'),
        ('D', 'Option D'),
    ]

    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    question_text = models.TextField()

    option_a = models.CharField(max_length=255)
    option_b = models.CharField(max_length=255)
    option_c = models.CharField(max_length=255)
    option_d = models.CharField(max_length=255)

    correct_answer = models.CharField(max_length=1, choices=ANSWER_CHOICES)

    difficulty = models.CharField(max_length=10, choices=DIFFICULTY)

    marks = models.IntegerField(default=1)

    def save(self, *args, **kwargs):
        # Normalize so answer-checking is never broken by case (A vs a)
        if self.correct_answer:
            self.correct_answer = self.correct_answer.strip().upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.question_text[:50]