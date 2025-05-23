import logging

from rest_framework import generics, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from users.models import Follow

from .models import User
from .pagination import LimitPageNumberPagination
from .serializers import SetAvatarSerializer, UserListSerializer

logger = logging.getLogger(__name__)


class FollowViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    @action(detail=True, methods=["post"])
    def subscribe(self, request, pk=None):
        from .serializers import SubscribeSerializer, SubscriptionSerializer
        serializer = SubscribeSerializer(
            data={"author_id": pk},
            context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        author = User.objects.get(pk=pk)
        Follow.objects.create(user=request.user, author=author)
        out_serializer = SubscriptionSerializer(
            author,
            context={"request": request},
        )
        return Response(out_serializer.data, status=status.HTTP_201_CREATED)

    @subscribe.mapping.delete
    def unsubscribe(self, request, pk=None):
        from .serializers import UnsubscribeSerializer
        serializer = UnsubscribeSerializer(
            data={"author_id": pk},
            context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        author = User.objects.get(pk=pk)
        follow = Follow.objects.filter(user=request.user, author=author)
        follow.delete()
        return Response(
            {"success": "Подписка удалена."},
            status=status.HTTP_204_NO_CONTENT,
        )

    @action(detail=False, methods=["get"], url_path="subscriptions")
    def subscriptions(self, request):
        user = request.user
        follows = Follow.objects.filter(user=user).select_related("author")
        authors = [f.author for f in follows]
        from .serializers import SubscriptionSerializer

        paginator = LimitPageNumberPagination()
        page = paginator.paginate_queryset(authors, request)
        serializer = SubscriptionSerializer(
            page, many=True, context={"request": request}
        )
        return paginator.get_paginated_response(serializer.data)


class SetAvatarView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request):
        serializer = SetAvatarSerializer(request.user, data=request.data)
        if serializer.is_valid():
            serializer.save()
            user = request.user
            avatar_url = user.avatar.url if user.avatar else None
            return Response({"avatar": avatar_url}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request):
        user = request.user
        user.avatar.delete(save=True)
        return Response(status=status.HTTP_204_NO_CONTENT)


class UserDetailView(generics.RetrieveAPIView):
    queryset = User.objects.all()
    serializer_class = UserListSerializer
    lookup_field = "id"
    permission_classes = [AllowAny]
