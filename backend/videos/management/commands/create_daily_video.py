from django.core.management.base import BaseCommand

from videos.models import VideoJob


class Command(BaseCommand):
    help = "Create and queue the daily automated video job."

    def add_arguments(self, parser):
        parser.add_argument("--title", default="Pixora Motivational Reel")
        parser.add_argument("--theme", default="Focus")

    def handle(self, *args, **options):
        job = VideoJob.objects.create(
            title=options["title"],
            theme=options["theme"],
            trigger="daily",
            status="queued",
        )
        try:
            from videos.tasks import run_video_job_task

            run_video_job_task.delay(job.id)
            self.stdout.write(self.style.SUCCESS(f"Queued daily video job {job.id}"))
        except Exception:
            self.stdout.write(self.style.WARNING(f"Created daily video job {job.id}; worker queue was not available"))
