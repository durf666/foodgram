from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import (
    FollowViewSet,
    SetAvatarView,
    UserDetailView,
    UserMeView,
    UsersView,
)

router = DefaultRouter()
router.register(r"", FollowViewSet, basename="follow")

urlpatterns = [
    path("", UsersView.as_view(), name="users"),  # GET, POST /users/
    path("me/", UserMeView.as_view(), name="user-me"),  # GET /users/me/
    path("me/avatar/", SetAvatarView.as_view(), name="set-avatar"),
    path("<int:id>/", UserDetailView.as_view(), name="user-detail"),
    *router.urls,
]
