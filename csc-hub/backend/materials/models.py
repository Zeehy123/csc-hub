from django.conf import settings
from django.db import models

from courses.models import Course, Topic


class Material(models.Model):
    """Study material a student added (file, link or pasted text).

    Only the extracted TEXT is stored, never the uploaded file itself.
    Materials are private to the student who added them.
    """

    class Kind(models.TextChoices):
        FILE = 'file', 'File'
        LINK = 'link', 'Link'
        TEXT = 'text', 'Pasted text'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='materials')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='materials')
    topic = models.ForeignKey(Topic, null=True, blank=True, on_delete=models.SET_NULL, related_name='materials')
    title = models.CharField(max_length=200)
    kind = models.CharField(max_length=5, choices=Kind.choices)
    source_url = models.URLField(max_length=1000, blank=True)
    filename = models.CharField(max_length=255, blank=True)
    text = models.TextField()
    char_count = models.PositiveIntegerField(default=0)
    truncated = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} ({self.user})'


class Insight(models.Model):
    """Cached AI output for a material (summary, explanation level, key terms)."""

    class Kind(models.TextChoices):
        SUMMARY = 'summary', 'Summary'
        EXPLAIN = 'explain', 'Explanation'
        KEY_TERMS = 'key_terms', 'Key terms'

    material = models.ForeignKey(Material, on_delete=models.CASCADE, related_name='insights')
    kind = models.CharField(max_length=10, choices=Kind.choices)
    level = models.CharField(max_length=10, blank=True, default='')
    content = models.JSONField()
    provider = models.CharField(max_length=10, blank=True)
    created_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('material', 'kind', 'level')
