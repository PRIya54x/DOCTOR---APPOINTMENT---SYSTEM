from django.db import migrations


SPECIALIZATIONS = (
    ('Family Medicine', 'Primary and ongoing care for people of all ages.'),
    ('Cardiology', 'Care for heart and cardiovascular health.'),
    ('Dermatology', 'Care for skin, hair, and nail conditions.'),
    ('Pediatrics', 'Primary and preventive care for children.'),
    ('Orthopedics', 'Care for bones, joints, and movement.'),
)


def add_specializations(apps, schema_editor):
    specialization_model = apps.get_model('doctors', 'Specialization')
    database = schema_editor.connection.alias
    for name, description in SPECIALIZATIONS:
        specialization_model.objects.using(database).get_or_create(
            name=name,
            defaults={'description': description},
        )


class Migration(migrations.Migration):
    dependencies = [
        ('doctors', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(add_specializations, migrations.RunPython.noop),
    ]