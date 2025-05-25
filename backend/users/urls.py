from django.urls import path

from .views import FollowViewSet, me_view

follow = FollowViewSet.as_view({
    'post': 'subscribe',
    'delete': 'unsubscribe',
})
subscriptions = FollowViewSet.as_view({
    'get': 'subscriptions',
})
avatar = FollowViewSet.as_view({
    'put': 'avatar',
    'delete': 'avatar',
})

urlpatterns = [
    path('me/', me_view, name='user-me'),  # Кастомная ручка для /me/
    path('subscriptions/', subscriptions, name='user-subscriptions'),
    path('me/avatar/', avatar, name='user-avatar'),  # Путь для аватара
    path('<int:pk>/subscribe/', follow, name='user-subscribe'),
]
