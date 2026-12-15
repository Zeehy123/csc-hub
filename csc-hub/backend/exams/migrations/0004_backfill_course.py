from django.db import migrations


def fill_course(apps, schema_editor):
    """Existing (official) questions get their course from their topic."""
    for name in ('ExamItem', 'Scenario'):
        Model = apps.get_model('exams', name)
        for obj in Model.objects.filter(course__isnull=True, topic__isnull=False).select_related('topic'):
            obj.course_id = obj.topic.course_id
            obj.save(update_fields=['course'])


class Migration(migrations.Migration):
    dependencies = [('exams', '0003_examitem_material_examitem_owner_scenario_course_and_more')]
    operations = [migrations.RunPython(fill_course, migrations.RunPython.noop)]
