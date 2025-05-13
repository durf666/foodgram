from rest_framework import status
from rest_framework.response import Response
from djoser.views import TokenCreateView
from rest_framework import generics
from rest_framework.pagination import PageNumberPagination
from .models import User
from .serializers import TokenCreateSerializer, UserSerializer
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from recipes.models import Follow

class FollowViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    @action(detail=True, methods=['post'])
    def subscribe(self, request, pk=None):
        user = request.user
        try:
            author = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response({'errors': 'Автор не найден.'}, status=status.HTTP_404_NOT_FOUND)
        if author == user:
            return Response({'errors': 'Нельзя подписаться на себя.'}, status=status.HTTP_400_BAD_REQUEST)
        if Follow.objects.filter(user=user, author=author).exists():
            return Response({'errors': 'Уже подписан.'}, status=status.HTTP_400_BAD_REQUEST)
        Follow.objects.create(user=user, author=author)
        return Response({'success': f'Подписка на {author} оформлена!'}, status=status.HTTP_201_CREATED)

    @subscribe.mapping.delete
    def unsubscribe(self, request, pk=None):
        user = request.user
        try:
            author = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response({'errors': 'Автор не найден.'}, status=status.HTTP_404_NOT_FOUND)
        follow = Follow.objects.filter(user=user, author=author)
        if follow.exists():
            follow.delete()
            return Response({'success': 'Подписка удалена.'}, status=status.HTTP_204_NO_CONTENT)
        return Response({'errors': 'Вы не были подписаны.'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def subscriptions(self, request):
        user = request.user
        follows = Follow.objects.filter(user=user).select_related('author')
        data = [
            {
                'id': f.author.id,
                'email': f.author.email,
                'username': f.author.username,
                'first_name': f.author.first_name,
                'last_name': f.author.last_name,
            } for f in follows
        ]
        return Response(data)

class CustomTokenCreateView(TokenCreateView):
    serializer_class = TokenCreateSerializer

    def _action(self, serializer):
        print(f"[Кейт-лог] Попытка входа с данными: {serializer.validated_data}")
        return super()._action(serializer)

class UserListView(generics.ListAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    pagination_class = PageNumberPagination

class UserDetailView(generics.RetrieveAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    lookup_field = 'id'
