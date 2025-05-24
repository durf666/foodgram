import logging

from rest_framework import generics, status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from users.models import Follow

from .models import User, Follow
from .pagination import LimitPageNumberPagination
from .serializers import SetAvatarSerializer, UserListSerializer, SubscribeSerializer, SubscriptionSerializer, UnsubscribeSerializer

logger = logging.getLogger(__name__)


@api_view(['GET'])
@permission_classes([AllowAny])
def me_view(request):
    """
    Кастомная вьюха для /api/users/me/ для неавторизованных пользователей
    """
    if not request.user.is_authenticated:
        return Response(
            {"detail": "Authentication credentials were not provided."},
            status=status.HTTP_401_UNAUTHORIZED
        )
    # Если пользователь авторизован, возвращаем его данные
    serializer = UserListSerializer(request.user, context={'request': request})
    return Response(serializer.data)


class FollowViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    @action(detail=True, methods=["post"])
    def subscribe(self, request, pk=None):
        serializer = SubscribeSerializer(
            data={"author_id": pk},
            context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        follow = serializer.save()
        out_serializer = SubscriptionSerializer(
            follow.author,
            context={"request": request},
        )
        return Response(out_serializer.data, status=status.HTTP_201_CREATED)

    @subscribe.mapping.delete
    def unsubscribe(self, request, pk=None):
        serializer = UnsubscribeSerializer(
            data={"author_id": pk},
            context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.delete()
        return Response(
            {"success": "Подписка удалена."},
            status=status.HTTP_204_NO_CONTENT,
        )

    @action(detail=False, methods=["get"], url_path="subscriptions")
    def subscriptions(self, request):
        user = request.user
        follows = Follow.objects.filter(user=user).select_related("author")
        authors = [f.author for f in follows]

        paginator = LimitPageNumberPagination()
        page = paginator.paginate_queryset(authors, request)
        serializer = SubscriptionSerializer(
            page, many=True, context={"request": request}
        )
        return paginator.get_paginated_response(serializer.data)
    
    @action(detail=False, methods=["put", "delete"], url_path="avatar")
    def avatar(self, request):
        if request.method == "PUT":
            serializer = SetAvatarSerializer(request.user, data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            user = request.user
            avatar_url = user.avatar.url if user.avatar else None
            return Response({"avatar": avatar_url}, status=status.HTTP_200_OK)
        elif request.method == "DELETE":
            user = request.user
            user.avatar.delete(save=True)
            return Response(status=status.HTTP_204_NO_CONTENT)


# UserDetailView удалён, так как djoser уже предоставляет эту функциональность
# Настройки для djoser находятся в settings.py в DJOSER['SERIALIZERS'] и DJOSER['PERMISSIONS']
