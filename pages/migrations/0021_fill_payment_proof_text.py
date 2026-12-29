"""Move the proof of payment steps from the template into the CMS."""
from django.db import migrations

STEPS = (
    '<ol>'
    '<li>Log in and open <a href="/dashboard/my-submissions/">My Submissions</a>.</li>'
    '<li>Open the accepted manuscript you paid for.</li>'
    '<li>Under <strong>Publication Fee</strong>, upload your receipt (PDF, JPG or PNG, up to 5 MB).</li>'
    '<li>The editorial office will check it, and you will be notified once your payment is confirmed.</li>'
    '</ol>'
)


def fill_steps(apps, schema_editor):
    PublicationFeesPage = apps.get_model('pages', 'PublicationFeesPage')
    PublicationFeesPage.objects.filter(pk=1, payment_proof_text='').update(payment_proof_text=STEPS)


class Migration(migrations.Migration):

    dependencies = [('pages', '0020_payment_proof_instructions')]

    operations = [migrations.RunPython(fill_steps, migrations.RunPython.noop)]
