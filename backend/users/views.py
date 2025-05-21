from djoser.views import TokenCreateView
from rest_framework import generics, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from recipes.models import Follow

from .models import User
from .pagination import LimitPageNumberPagination
from .serializers import (SetAvatarSerializer, TokenCreateSerializer,
                          UserCreateSerializer, UserListSerializer,
                          UserSerializer, UserWithRecipesSerializer)


class UsersView(generics.GenericAPIView):
    queryset = User.objects.all()
    serializer_class = UserListSerializer
    permission_classes = [AllowAny]
    pagination_class = LimitPageNumberPagination

    def get(self, request, *args, **kwargs):
        users = self.get_queryset()
        page = self.paginate_queryset(users)
        if page is not None:
            serializer = self.get_serializer(
                page, many=True, context={"request": request}
            )
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(
            users,
            many=True,
            context={"request": request},
        )
        return Response(serializer.data)

    def post(self, request, *args, **kwargs):
        serializer = UserCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        from .serializers import UserSerializer

        response_serializer = UserSerializer(user)
        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED,
        )


class FollowViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    @action(detail=True, methods=["post"])
    def subscribe(self, request, pk=None):
        user = request.user
        try:
            author = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response(
                {"errors": "Автор не найден."},
                status=status.HTTP_404_NOT_FOUND,
            )
        if author == user:
            return Response(
                {"errors": "Нельзя подписаться на себя."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if Follow.objects.filter(user=user, author=author).exists():
            return Response(
                {"errors": "Уже подписан."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        Follow.objects.create(user=user, author=author)
        serializer = UserWithRecipesSerializer(
            author,
            context={"request": request},
        )
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @subscribe.mapping.delete
    def unsubscribe(self, request, pk=None):
        user = request.user
        try:
            author = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response(
                {"errors": "Автор не найден."},
                status=status.HTTP_404_NOT_FOUND,
            )
        follow = Follow.objects.filter(user=user, author=author)
        if follow.exists():
            follow.delete()
            return Response(
                {"success": "Подписка удалена."},
                status=status.HTTP_204_NO_CONTENT,
            )
        return Response(
            {"errors": "Вы не были подписаны."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    @action(detail=False, methods=["get"], url_path="subscriptions")
    def subscriptions(self, request):
        user = request.user
        follows = Follow.objects.filter(user=user).select_related("author")
        authors = [f.author for f in follows]
        from .serializers import UserWithRecipesSerializer

        paginator = LimitPageNumberPagination()
        page = paginator.paginate_queryset(authors, request)
        serializer = UserWithRecipesSerializer(
            page, many=True, context={"request": request}
        )
        return paginator.get_paginated_response(serializer.data)


class CustomTokenCreateView(TokenCreateView):
    serializer_class = TokenCreateSerializer

    def _action(self, serializer):
        print(f" Попытка входа с данными: {serializer.validated_data}")
        return super()._action(serializer)


class UserListView(generics.ListAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    pagination_class = LimitPageNumberPagination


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


class UserMeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        from .serializers import UserMeSerializer

        serializer = UserMeSerializer(
            request.user,
            context={"request": request},
        )
        return Response(serializer.data)


class UserDetailView(generics.RetrieveAPIView):
    queryset = User.objects.all()
    serializer_class = UserListSerializer
    lookup_field = "id"
