from django.db import models
from django.contrib.auth.models import User

class Question(models.Model):
    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    ]
    
    LANGUAGE_CHOICES = [
        ('python', 'Python'),
        ('java', 'Java'),
        ('javascript', 'JavaScript'),
        ('cpp', 'C++'),
        ('c', 'C'),
    ]
    
    title = models.CharField(max_length=200)
    description = models.TextField()
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default='easy')
    language = models.CharField(max_length=20, choices=LANGUAGE_CHOICES, default='python')
    starter_code = models.TextField(blank=True, null=True, help_text="Optional starter code template (deprecated)")
    starter_code_python = models.TextField(blank=True, null=True, help_text="Python starter code")
    starter_code_java = models.TextField(blank=True, null=True, help_text="Java starter code")
    starter_code_javascript = models.TextField(blank=True, null=True, help_text="JavaScript starter code")
    starter_code_cpp = models.TextField(blank=True, null=True, help_text="C++ starter code")
    starter_code_c = models.TextField(blank=True, null=True, help_text="C starter code")
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.title} ({self.get_difficulty_display()})"
    
    class Meta:
        ordering = ['-created_at']

class TestCase(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='test_cases')
    input_data = models.TextField(help_text="Input for the test case")
    expected_output = models.TextField(help_text="Expected output")
    explanation = models.TextField(blank=True, null=True, help_text="Explanation of the test case")
    is_example = models.BooleanField(default=False, help_text="Show as example to users")
    
    def __str__(self):
        return f"Test case for {self.question.title}"
    
    class Meta:
        ordering = ['id']
