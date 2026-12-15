from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase


class UpgradeFromVersionOneTest(TransactionTestCase):
    """A database created before the AI feature must upgrade cleanly."""

    def test_existing_questions_get_their_course(self):
        before = [('exams', '0001_initial')]
        executor = MigrationExecutor(connection)
        executor.migrate(before)
        old = executor.loader.project_state(before).apps

        Course, Topic, ExamItem, Scenario = (old.get_model('courses', 'Course'), old.get_model('courses', 'Topic'),
                                             old.get_model('exams', 'ExamItem'), old.get_model('exams', 'Scenario'))
        course = Course.objects.create(code='OLD 101', slug='old-101', title='Old course', units=2)
        topic = Topic.objects.create(course=course, order=1, title='Old topic')
        item = ExamItem.objects.create(topic=topic, kind='theory', text='An old question', marks=5)
        scenario = Scenario.objects.create(topic=topic, title='Old case', case_text='...')

        executor = MigrationExecutor(connection)
        executor.migrate(executor.loader.graph.leaf_nodes())

        from exams.models import ExamItem as NewItem, Scenario as NewScenario
        migrated = NewItem.objects.get(pk=item.pk)
        self.assertEqual(migrated.course_id, course.pk)
        self.assertIsNone(migrated.owner_id)                 # stays an official question
        self.assertFalse(migrated.ai_generated)
        self.assertEqual(NewScenario.objects.get(pk=scenario.pk).course_id, course.pk)
