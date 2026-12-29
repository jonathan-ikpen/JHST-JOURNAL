"""Correct live CMS content reported by the team.

Only known placeholder/old values are replaced, so anything already edited in
the admin is left alone.
"""
from django.db import migrations


def correct_content(apps, schema_editor):
    ContactPage = apps.get_model('pages', 'ContactPage')
    PublicationFeesPage = apps.get_model('pages', 'PublicationFeesPage')
    AuthorGuidelinesPage = apps.get_model('pages', 'AuthorGuidelinesPage')
    TeamMember = apps.get_model('pages', 'TeamMember')

    ContactPage.objects.filter(pk=1, principal_email='eic@jhst.org').update(
        principal_name='Dr. Fredrick B. Owoyemi',
        principal_email='owoyemi_fb@pti.edu.ng',
        principal_email_2='jhst@pti.edu.ng',
    )
    ContactPage.objects.filter(pk=1, principal_phone='+234 800 123 4567').update(
        principal_phone='+2348033534864',
    )

    fees = PublicationFeesPage.objects.filter(pk=1)
    fees.filter(domestic_fee='₦30,000').update(domestic_fee='₦50,000')
    fees.filter(payment_methods_text__contains='will be included in the acceptance letter').update(
        payment_methods_text=(
            '<p>Pay by bank transfer to the account below, and only after your manuscript has '
            'been accepted for publication.</p>'
        ),
    )
    fees.filter(bank_account_number='').update(
        bank_account_name='PTI RESEARCH GRANT',
        bank_account_number='1229744647',
        bank_name='Zenith Bank',
        payment_confirm_phone='08033534864',
        payment_confirm_email='owoyemi_fb@pti.edu.ng',
    )

    for page in AuthorGuidelinesPage.objects.filter(pk=1):
        page.publication_fees_text = page.publication_fees_text.replace(
            'Thirty Thousand Naira only (₦30,000.00)', 'Fifty Thousand Naira only (₦50,000.00)',
        ).replace(
            'Payment details will be provided upon acceptance.',
            'Payment details are on the Publication Fees page.',
        )
        page.save(update_fields=['publication_fees_text'])

    TeamMember.objects.filter(name='Prof. Folade Gbenga').update(name='Prof. Falode Gbenga')


class Migration(migrations.Migration):

    dependencies = [('pages', '0017_payment_details')]

    operations = [migrations.RunPython(correct_content, migrations.RunPython.noop)]
