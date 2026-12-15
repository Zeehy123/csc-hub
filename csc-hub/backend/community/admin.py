from django.contrib import admin

from .models import Answer, Question


class AnswerInline(admin.StackedInline):
    model = Answer
    extra = 0


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('title', 'topic', 'author', 'is_resolved', 'created_at')
    list_filter = ('is_resolved', 'topic__course')
    search_fields = ('title', 'body')
    inlines = [AnswerInline]
