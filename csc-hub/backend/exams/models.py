from django.conf import settings
from django.db import models

from courses.models import Course, Topic
from materials.models import Material


class Scenario(models.Model):
    """A case study that several sub-questions refer to."""
    topic = models.ForeignKey(Topic, null=True, blank=True, on_delete=models.CASCADE, related_name='scenarios')
    course = models.ForeignKey(Course, null=True, blank=True, on_delete=models.CASCADE, related_name='scenarios')
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.CASCADE,
                              related_name='own_scenarios', help_text='Empty = official, visible to everyone.')
    material = models.ForeignKey(Material, null=True, blank=True, on_delete=models.CASCADE, related_name='scenarios')
    title = models.CharField(max_length=200)
    case_text = models.TextField()

    def save(self, *args, **kwargs):
        if not self.course_id and self.topic_id:
            self.course_id = self.topic.course_id
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class ExamItem(models.Model):
    class Kind(models.TextChoices):
        MCQ = 'mcq', 'Multiple choice'
        THEORY = 'theory', 'Theory'
        SCENARIO = 'scenario', 'Scenario part'

    class Difficulty(models.TextChoices):
        EASY = 'easy', 'Easy'
        MEDIUM = 'medium', 'Medium'
        HARD = 'hard', 'Hard'

    topic = models.ForeignKey(Topic, null=True, blank=True, on_delete=models.CASCADE, related_name='items')
    course = models.ForeignKey(Course, null=True, blank=True, on_delete=models.CASCADE, related_name='items')
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.CASCADE,
                              related_name='own_items', help_text='Empty = official, visible to everyone.')
    material = models.ForeignKey(Material, null=True, blank=True, on_delete=models.CASCADE, related_name='items')
    ai_generated = models.BooleanField(default=False)
    kind = models.CharField(max_length=10, choices=Kind.choices)
    text = models.TextField()
    marks = models.PositiveSmallIntegerField(default=1)
    difficulty = models.CharField(max_length=8, choices=Difficulty.choices, default=Difficulty.MEDIUM)
    explanation = models.TextField(blank=True, help_text='Shown after answering (MCQ).')
    model_answer = models.TextField(blank=True, help_text='For theory and scenario parts.')
    marking_scheme = models.TextField(blank=True)
    scenario = models.ForeignKey(Scenario, null=True, blank=True, on_delete=models.CASCADE, related_name='items')
    order = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['topic', 'order', 'id']

    def save(self, *args, **kwargs):
        if not self.course_id and self.topic_id:
            self.course_id = self.topic.course_id
        super().save(*args, **kwargs)

    def __str__(self):
        return f'[{self.kind}] {self.text[:60]}'


class Choice(models.Model):
    item = models.ForeignKey(ExamItem, on_delete=models.CASCADE, related_name='choices')
    text = models.CharField(max_length=300)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return self.text


class Attempt(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='attempts')
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    topic = models.ForeignKey(Topic, null=True, blank=True, on_delete=models.SET_NULL)
    kind = models.CharField(max_length=10, choices=ExamItem.Kind.choices)
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    score = models.FloatField(default=0)
    total = models.FloatField(default=0)
    time_limit_sec = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        ordering = ['-started_at']


class AttemptAnswer(models.Model):
    attempt = models.ForeignKey(Attempt, on_delete=models.CASCADE, related_name='answers')
    item = models.ForeignKey(ExamItem, on_delete=models.CASCADE)
    choice = models.ForeignKey(Choice, null=True, blank=True, on_delete=models.SET_NULL)
    text = models.TextField(blank=True)
    is_correct = models.BooleanField(null=True, blank=True)
    awarded = models.FloatField(default=0)

    class Meta:
        ordering = ['id']
