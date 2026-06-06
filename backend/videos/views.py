from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.response import Response

from .models import VideoJob
from .serializers import CreateVideoJobSerializer, VideoJobSerializer
from .tasks import run_video_job


@extend_schema(
    responses={
        200: OpenApiResponse(
            response=dict,
            description="Service health check response.",
        )
    },
    summary="Check API health",
)
@api_view(["GET"])
def health(_request):
    return Response({"status": "ok"})


@extend_schema(tags=["video-jobs"])
class VideoJobViewSet(viewsets.ModelViewSet):
    queryset = VideoJob.objects.all()

    def get_serializer_class(self):
        if self.action == "create":
            return CreateVideoJobSerializer
        return VideoJobSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        job = VideoJob.objects.create(**serializer.validated_data, status="queued")
        try:
            from .tasks import run_video_job_task

            run_video_job_task.delay(job.id)
        except Exception:
            pass
        return Response(VideoJobSerializer(job, context={"request": request}).data, status=status.HTTP_201_CREATED)

    @extend_schema(
        request=None,
        responses={200: VideoJobSerializer},
        summary="Run a video job immediately",
    )
    @action(detail=True, methods=["post"])
    def run_now(self, request, pk=None):
        job = self.get_object()
        run_video_job(job.id)
        return Response(VideoJobSerializer(job, context={"request": request}).data)
