from django.urls import path

from .views import (
    ChallengeCreateView,
    ChallengeDetailView,
    ChallengeListView,
    ChallengeModerationView,
    UpvoteToggleView,
)

app_name = "challenges"
urlpatterns = [
    path("", ChallengeListView.as_view(), name="list"),
    path("submit/", ChallengeCreateView.as_view(), name="create"),
    path("<int:pk>/", ChallengeDetailView.as_view(), name="detail"),
    path("<int:pk>/upvote/", UpvoteToggleView.as_view(), name="upvote"),
    path("<int:pk>/moderate/<str:action>/", ChallengeModerationView.as_view(), name="moderate"),
]
