from django.contrib.auth.decorators import login_required
from django.urls import path

from .views import (
    CivicLoginView,
    CivicLogoutView,
    NotificationListView,
    ProfileEditView,
    RegisterView,
)

app_name = "accounts"
urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", CivicLoginView.as_view(), name="login"),
    path("logout/", CivicLogoutView.as_view(), name="logout"),
    path("profile/", login_required(ProfileEditView.as_view()), name="profile"),
    path(
        "notifications/",
        login_required(NotificationListView.as_view()),
        name="notifications",
    ),
]
