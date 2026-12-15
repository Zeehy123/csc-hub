from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = 'student', 'Student'
        CONTRIBUTOR = 'contributor', 'Contributor'  # course reps who add content
        ADMIN = 'admin', 'Admin'

    role = models.CharField(max_length=12, choices=Role.choices, default=Role.STUDENT)
    level = models.CharField(max_length=10, blank=True, default='400L')
    matric_no = models.CharField(max_length=30, blank=True)

    def save(self, *args, **kwargs):
        if self.is_superuser:
            self.role = self.Role.ADMIN
        super().save(*args, **kwargs)

    @property
    def can_contribute(self):
        return self.is_superuser or self.role in (self.Role.CONTRIBUTOR, self.Role.ADMIN)

    @property
    def is_admin_role(self):
        return self.is_superuser or self.role == self.Role.ADMIN
