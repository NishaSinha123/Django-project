from django.urls import path

from .views import (
    ProjectDetailView,
    ProposalCreateView,
    ProposalDecisionView,
    ProposalDetailView,
)

app_name = "collaboration"
urlpatterns = [
    path("challenges/<int:challenge_pk>/propose/", ProposalCreateView.as_view(), name="proposal_create"),
    path("proposals/<int:pk>/", ProposalDetailView.as_view(), name="proposal_detail"),
    path("proposals/<int:pk>/<str:decision>/", ProposalDecisionView.as_view(), name="proposal_decision"),
    path("projects/<int:pk>/", ProjectDetailView.as_view(), name="project_detail"),
]
