from djoser.serializers import UserCreateSerializer as BaseUserCreateSerializer, TokenCreateSerializer as BaseTokenCreateSerializer
from rest_framework import serializers
from .models import User

class UserCreateSerializer(BaseUserCreateSerializer):
    class Meta(BaseUserCreateSerializer.Meta):
        fields = ('email', 'username', 'password', 'first_name', 'last_name')
        extra_kwargs = {'password': {'write_only': True}}

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'email', 'username', 'first_name', 'last_name', 'avatar', 'bio')

class TokenCreateSerializer(BaseTokenCreateSerializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(required=True, style={"input_type": "password"})
    username = None  # Убираем поле username

    def validate(self, attrs):
        attrs["username"] = attrs.get("email")
        return super().validate(attrs)
