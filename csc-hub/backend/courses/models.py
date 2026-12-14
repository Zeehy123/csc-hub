from django.conf import settings
from django.db import models


class Course(models.Model):
    class Status(models.TextChoices):
        CORE = 'C', 'Core'
        ELECTIVE = 'E', 'Elective'

    code = models.CharField(max_length=10, unique=True)
    title = models.CharField(max_length=200)
    units = models.PositiveSmallIntegerField()
    status = models.CharField(max_length=1, choices=Status.choices, default=Status.CORE)
    lecturers = models.CharField(max_length=300, blank=True)
    semester = models.CharField(max_length=10, blank=True)
    description = models.TextField(blank=True)
    color = models.CharField(max_length=7, default='#8b5cf6')

    class Meta:
        ordering = ['code']

    def __str__(self):
        return f'{self.code}: {self.title}'


class Topic(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='topics')
    order = models.PositiveSmallIntegerField(default=1)
    title = models.CharField(max_length=200)
    summary = models.TextField(blank=True)

    class Meta:
        ordering = ['course', 'order']

    def __str__(self):
        return f'{self.course.code} · {self.order}. {self.title}'


class Resource(models.Model):
    class Kind(models.TextChoices):
        SLIDES = 'slides', 'Slides'
        PDF = 'pdf', 'PDF / handout'
        VIDEO = 'video', 'Video'
        LINK = 'link', 'Web link'
        PAST_QUESTION = 'past', 'Past question'

    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name='resources')
    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.LINK)
    title = models.CharField(max_length=200)
    url = models.URLField()
    description = models.CharField(max_length=300, blank=True)
    added_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title