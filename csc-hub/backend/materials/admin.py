from django.contrib import admin

from .models import Insight, Material


@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'course', 'kind', 'char_count', 'created_at')
    list_filter = ('kind', 'course')
    exclude = ('text',)      # students' private material is not shown in the admin


@admin.register(Insight)
class InsightAdmin(admin.ModelAdmin):
    list_display = ('material', 'kind', 'level', 'provider', 'created_at')
