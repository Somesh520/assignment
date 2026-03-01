from django.core.management.base import BaseCommand
from api.tasks import ingest_data_task

class Command(BaseCommand):
    help = 'Triggers the background task to ingest customer and loan data from Excel files.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Triggering ingest data task...'))
        ingest_data_task.delay()
        self.stdout.write(self.style.SUCCESS('Task triggered successfully. Check celery logs for progress.'))
