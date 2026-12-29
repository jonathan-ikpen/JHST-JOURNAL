"""Set the international publication fee to $40 on both pages that state it."""
from django.db import migrations


def set_international_fee(apps, schema_editor):
    PublicationFeesPage = apps.get_model('pages', 'PublicationFeesPage')
    AuthorGuidelinesPage = apps.get_model('pages', 'AuthorGuidelinesPage')

    PublicationFeesPage.objects.filter(pk=1, international_fee='$20').update(international_fee='$40')
    for page in AuthorGuidelinesPage.objects.filter(pk=1):
        page.publication_fees_text = page.publication_fees_text.replace(
            'One Hundred Dollars (100 USD)', 'Forty Dollars (40 USD)',
        )
        page.save(update_fields=['publication_fees_text'])


class Migration(migrations.Migration):

    dependencies = [('pages', '0018_correct_fees_and_contact')]

    operations = [migrations.RunPython(set_international_fee, migrations.RunPython.noop)]
