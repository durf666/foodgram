from djoser.serializers import (
    TokenCreateSerializer as BaseTokenCreateSerializer,
)
from djoser.serializers import UserCreateSerializer as BaseUserCreateSerializer
from drf_extra_fields.fields import Base64ImageField
from rest_framework import serializers

from .models import User


class UserWithRecipesSerializer(serializers.ModelSerializer):
    is_subscribed = serializers.SerializerMethodField()
    recipes = serializers.SerializerMethodField()
    recipes_count = serializers.SerializerMethodField()
    avatar = serializers.ImageField(required=False, allow_null=True)

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "first_name",
            "last_name",
            "email",
            "is_subscribed",
            "recipes",
            "recipes_count",
            "avatar",
        )
        extra_kwargs = {"avatar": {"required": False, "allow_null": True}}

    def get_is_subscribed(self, obj):
        user = self.context["request"].user
        if user.is_anonymous:
            return False
        return user.follower.filter(author=obj).exists()

    def get_recipes(self, obj):
        from recipes.serializers import RecipeShortSerializer

        request = self.context.get("request", None)
        limit = request.query_params.get("recipes_limit") if request else None
        recipes = obj.recipe_set.all() if hasattr(obj, "recipe_set") else []
        if limit is not None:
            try:
                limit = int(limit)
                if limit > 0:
                    recipes = recipes[:limit]
            except (ValueError, TypeError):
                pass
        # Всегда возвращаем массив,
        return (
            RecipeShortSerializer(
                recipes,
                many=True,
                context={"request": request},
            ).data
            if recipes is not None
            else []
        )

    def get_recipes_count(self, obj):
        return obj.recipe_set.count()


class UserCreateSerializer(BaseUserCreateSerializer):
    first_name = serializers.CharField(
        required=True,
        allow_blank=False,
        max_length=150,
    )
    last_name = serializers.CharField(
        required=True,
        allow_blank=False,
        max_length=150,
    )

    class Meta(BaseUserCreateSerializer.Meta):
        fields = ("email", "username", "password", "first_name", "last_name")
        extra_kwargs = {"password": {"write_only": True}}


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "username",
            "first_name",
            "last_name",
            "avatar",
            "bio",
        )


class UserMeSerializer(serializers.ModelSerializer):
    is_subscribed = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "username",
            "first_name",
            "last_name",
            "avatar",
            "is_subscribed",
        )

    def get_is_subscribed(self, obj):
        user = self.context["request"].user
        if user.is_anonymous:
            return False
        return user.follower.filter(author=obj).exists()


class UserListSerializer(serializers.ModelSerializer):
    is_subscribed = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "username",
            "first_name",
            "last_name",
            "avatar",
            "is_subscribed",
        )

    def get_is_subscribed(self, obj):
        user = self.context["request"].user
        if user.is_anonymous:
            return False
        return user.follower.filter(author=obj).exists()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User

        fields = ("id", "email", "username", "first_name", "last_name")


class SetAvatarSerializer(serializers.ModelSerializer):
    avatar = Base64ImageField(required=True)

    class Meta:
        model = User
        fields = ("avatar",)


class TokenCreateSerializer(BaseTokenCreateSerializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(
        required=True,
        style={"input_type": "password"},
    )
    username = None  # Убираем поле username

    def validate(self, attrs):
        attrs["username"] = attrs.get("email")
        return super().validate(attrs)
