from django.urls import path

from .views import FollowViewSet, SetAvatarView, UserDetailView

follow = FollowViewSet.as_view({
    'post': 'subscribe',
    'delete': 'unsubscribe',
})
subscriptions = FollowViewSet.as_view({
    'get': 'subscriptions',
})

urlpatterns = [
    path("me/avatar/", SetAvatarView.as_view(), name="set-avatar"),
    path("<int:id>/", UserDetailView.as_view(), name="user-detail"),
    path("<int:pk>/subscribe/", follow, name="user-subscribe"),
    path("subscriptions/", subscriptions, name="user-subscriptions"),
]
