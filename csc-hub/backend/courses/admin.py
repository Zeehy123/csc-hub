from django.contrib import admin

from .models import Course, Resource, Topic


class TopicInline(admin.TabularInline):
    model = Topic
    extra = 0


class ResourceInline(admin.TabularInline):
    model = Resource
    extra = 0


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('code', 'title', 'units', 'status')
    inlines = [TopicInline]


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ('course', 'order', 'title')
    list_filter = ('course',)
    inlines = [ResourceInline]


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ('title', 'kind', 'topic', 'added_by', 'created_at')
    list_filter = ('kind', 'topic__course')
