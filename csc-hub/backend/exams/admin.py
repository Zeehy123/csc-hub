from django.contrib import admin

from .models import Attempt, Choice, ExamItem, Scenario


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 0


@admin.register(ExamItem)
class ExamItemAdmin(admin.ModelAdmin):
    list_display = ('short_text', 'kind', 'topic', 'marks', 'difficulty')
    list_filter = ('kind', 'difficulty', 'topic__course')
    search_fields = ('text',)
    inlines = [ChoiceInline]

    @admin.display(description='Question')
    def short_text(self, obj):
        return obj.text[:70]


@admin.register(Scenario)
class ScenarioAdmin(admin.ModelAdmin):
    list_display = ('title', 'topic')
    list_filter = ('topic__course',)


@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = ('user', 'course', 'kind', 'score', 'total', 'finished_at')
    list_filter = ('kind', 'course')
