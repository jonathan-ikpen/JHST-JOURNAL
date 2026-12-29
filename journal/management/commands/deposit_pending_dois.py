from django.core.management.base import BaseCommand
from journal.crossref import refresh_deposit, submit_article
from journal.models import Article


class Command(BaseCommand):
    help = (
        "Retry Crossref uploads that failed, mark DOIs as registered once they "
        "resolve, and report deposits Crossref rejected. Rejected articles are "
        "not resent until an editor or administrator resubmits them. "
        "Safe to run on a schedule (e.g. cron every 30 minutes)."
    )

    def handle(self, *args, **options):
        articles = Article.objects.filter(doi_status__in=('pending', 'failed')).exclude(doi__isnull=True)
        self.stdout.write(f"Found {articles.count()} article(s) with pending/failed DOIs.")
        for article in articles:
            label = f"[{article.id}] {article.doi}"
            try:
                status = refresh_deposit(article)
                if status == 'failed' or (status == 'pending' and not article.crossref_batch_id):
                    submit_article(article)
                    status = article.doi_status
            except Exception as e:  # noqa: BLE001 - one bad article must not stop the rest
                self.stdout.write(self.style.ERROR(f"{label} could not be checked: {type(e).__name__}"))
                continue
            if status == 'registered':
                self.stdout.write(self.style.SUCCESS(f"{label} is registered."))
            elif status == 'pending':
                self.stdout.write(f"{label} is waiting for Crossref.")
            else:
                self.stdout.write(self.style.ERROR(f"{label} {status}: {article.crossref_message}"))
        self.stdout.write(self.style.SUCCESS("Done."))
