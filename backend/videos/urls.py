from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import VideoJobViewSet, health

router = DefaultRouter()
router.register("video-jobs", VideoJobViewSet, basename="video-job")

urlpatterns = [
    path("health/", health),
    path("", include(router.urls)),
]
