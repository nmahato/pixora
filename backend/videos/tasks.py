from django.core.files import File
from django.utils import timezone

try:
    from reel_service.celery import app
except Exception:
    app = None

from .models import VideoJob
from .services import generate_video_artifact


def run_video_job(job_id):
    job = VideoJob.objects.get(id=job_id)
    job.status = "running"
    job.error = ""
    job.save(update_fields=["status", "error", "updated_at"])
    try:
        final_path, metadata = generate_video_artifact(job)
        with final_path.open("rb") as video_file:
            job.output_file.save(f"job-{job.id}.mp4", File(video_file), save=False)
        job.metadata = metadata
        job.status = "completed"
        job.completed_at = timezone.now()
        job.save()
    except Exception as exc:
        job.status = "failed"
        job.error = str(exc)
        job.save(update_fields=["status", "error", "updated_at"])
        raise


if app:
    run_video_job_task = app.task(name="videos.run_video_job")(run_video_job)
