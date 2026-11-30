from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from api.views import ChallengeViewSet, ProjectViewSet, ProposalViewSet
from dashboard.views import HomeView

router = DefaultRouter()
router.register("challenges", ChallengeViewSet, basename="challenge")
router.register("proposals", ProposalViewSet, basename="proposal")
router.register("projects", ProjectViewSet, basename="project")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", HomeView.as_view(), name="home"),
    path("accounts/", include("accounts.urls")),
    path("challenges/", include("challenges.urls")),
    path("collaboration/", include("collaboration.urls")),
    path("dashboard/", include("dashboard.urls")),
    path("api/", include((router.urls, "api"), namespace="api")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
