from django.contrib import admin
from .models import Question, TestCase

class TestCaseInline(admin.TabularInline):
    model = TestCase
    extra = 1
    fields = ['input_data', 'expected_output', 'is_example']

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['title', 'difficulty', 'language', 'created_by', 'created_at']
    list_filter = ['difficulty', 'language', 'created_at']
    search_fields = ['title', 'description']
    inlines = [TestCaseInline]
    
    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

@admin.register(TestCase)
class TestCaseAdmin(admin.ModelAdmin):
    list_display = ['question', 'is_example']
    list_filter = ['is_example']
