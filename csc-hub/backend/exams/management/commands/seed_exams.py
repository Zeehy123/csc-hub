from django.core.management.base import BaseCommand

from courses.models import Course, Topic
from exams.models import Choice, ExamItem, Scenario
from exams.seed_questions import QUESTIONS


class Command(BaseCommand):
    help = 'Load the sample MCQ, theory and scenario questions (safe to re-run; run seed_courses first)'

    def handle(self, *args, **options):
        created = 0
        for code, sets in QUESTIONS.items():
            try:
                course = Course.objects.get(code=code)
            except Course.DoesNotExist:
                self.stderr.write(f'Skipping {code}: run seed_courses first.')
                continue
            topics = {t.order: t for t in Topic.objects.filter(course=course)}

            for order, text, options, correct, explanation, diff in sets.get('mcq', []):
                item, new = ExamItem.objects.get_or_create(
                    topic=topics[order], kind='mcq', text=text,
                    defaults={'marks': 1, 'difficulty': diff, 'explanation': explanation})
                if new:
                    created += 1
                    for i, opt in enumerate(options):
                        Choice.objects.create(item=item, text=opt, is_correct=(i == correct))

            for order, text, marks, model, scheme, diff in sets.get('theory', []):
                _, new = ExamItem.objects.get_or_create(
                    topic=topics[order], kind='theory', text=text,
                    defaults={'marks': marks, 'difficulty': diff, 'model_answer': model, 'marking_scheme': scheme})
                created += new

            for sc in sets.get('scenario', []):
                scenario, _ = Scenario.objects.get_or_create(
                    topic=topics[sc['topic']], title=sc['title'], defaults={'case_text': sc['case']})
                for n, (text, marks, model, scheme) in enumerate(sc['parts'], start=1):
                    _, new = ExamItem.objects.get_or_create(
                        topic=scenario.topic, kind='scenario', scenario=scenario, text=text,
                        defaults={'marks': marks, 'difficulty': 'medium', 'model_answer': model,
                                  'marking_scheme': scheme, 'order': n})
                    created += new
            self.stdout.write(f'{code}: ready')
        self.stdout.write(self.style.SUCCESS(f'{created} new questions added'))
