from functools import wraps

from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.mixins import UserPassesTestMixin

from .models import User


def role_required(*roles):
    def check(user):
        return user.is_authenticated and (
            user.is_staff or user.role in roles
        )

    return user_passes_test(check)


class RoleRequiredMixin(UserPassesTestMixin):
    allowed_roles = ()

    def test_func(self):
        user = self.request.user
        return user.is_authenticated and (
            user.is_staff or user.role in self.allowed_roles
        )


def moderator_required(view_func):
    @wraps(view_func)
    @role_required(User.Role.MODERATOR)
    def wrapped(request, *args, **kwargs):
        return view_func(request, *args, **kwargs)

    return wrapped
