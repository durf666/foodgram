from rest_framework import status
from rest_framework.response import Response
from djoser.views import TokenCreateView
from rest_framework import generics
from rest_framework.pagination import PageNumberPagination
from .models import User
from .serializers import TokenCreateSerializer, UserSerializer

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
