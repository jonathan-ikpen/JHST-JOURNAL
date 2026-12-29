"""Hide the placeholder announcement welcoming people who are not on the board."""
from django.db import migrations


def hide_placeholder(apps, schema_editor):
    Announcement = apps.get_model('journal', 'Announcement')
    for text_field in ('short_description', 'content'):
        Announcement.objects.filter(**{
            f'{text_field}__contains': 'A. Johnson (Imperial College',
        }).update(is_active=False)


class Migration(migrations.Migration):

    dependencies = [('journal', '0023_payment_proof')]

    operations = [migrations.RunPython(hide_placeholder, migrations.RunPython.noop)]
