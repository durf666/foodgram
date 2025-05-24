from django.urls import path, include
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
    # Кастомные пути для пользователей (djoser уже подключен в корневом urls.py)
    path('me/', me_view, name='user-me'),  # Кастомная ручка для /me/
    path('subscriptions/', subscriptions, name='user-subscriptions'),
    path('me/avatar/', avatar, name='user-avatar'),  # Путь для аватара
    path('<int:pk>/subscribe/', follow, name='user-subscribe'),
    # Путь для профиля пользователя обрабатывается djoser
    # и настраивается в settings.py в DJOSER['SERIALIZERS'] и DJOSER['PERMISSIONS']
]
