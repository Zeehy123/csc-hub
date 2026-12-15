from django.core.management.base import BaseCommand

from courses.models import Course, Topic
from courses.seed_data import COURSES


class Command(BaseCommand):
    help = 'Create or update the 400L courses and starter topics (safe to re-run)'

    def handle(self, *args, **options):
        for c in COURSES:
            data = {k: v for k, v in c.items() if k not in ('code', 'topics')}
            course, created = Course.objects.update_or_create(code=c['code'], defaults=data)
            for i, title in enumerate(c['topics'], start=1):
                Topic.objects.get_or_create(course=course, order=i, defaults={'title': title})
            self.stdout.write(f"{'Created' if created else 'Updated'} {course.code} ({len(c['topics'])} topics)")
