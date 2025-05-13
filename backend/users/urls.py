from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import UserDetailView, FollowViewSet

router = DefaultRouter()
router.register(r'', FollowViewSet, basename='follow')

urlpatterns = [
    path('<int:id>/', UserDetailView.as_view(), name='user-detail'),
    *router.urls,
]
