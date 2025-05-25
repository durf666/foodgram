from django.contrib.auth.validators import UnicodeUsernameValidator
from djoser.serializers import (
    UserCreateSerializer as BaseUserCreateSerializer
)
from drf_extra_fields.fields import Base64ImageField
from rest_framework import serializers
from rest_framework.exceptions import NotFound

from recipes.models import Recipe
from users.models import Follow

from .models import User


class SubscribeSerializer(serializers.Serializer):
    author_id = serializers.IntegerField()

    def validate_author_id(self, value):
        user = self.context['request'].user
        try:
            author = User.objects.get(pk=value)
        except User.DoesNotExist:
            raise NotFound("Автор не найден.")

        if author == user:
            raise serializers.ValidationError("Нельзя подписаться на себя.")

        return value

    def create(self, validated_data):
        from django.db import IntegrityError
        request = self.context['request']
        author_id = validated_data['author_id']
        author = User.objects.get(pk=author_id)
        try:
            return Follow.objects.create(user=request.user, author=author)
        except IntegrityError:
            raise serializers.ValidationError(
                "Вы уже подписаны на этого автора!"
            )


class UnsubscribeSerializer(serializers.Serializer):
    author_id = serializers.IntegerField()

    def validate_author_id(self, value):
        from rest_framework.exceptions import NotFound
        request = self.context["request"]
        try:
            author = User.objects.get(pk=value)
        except User.DoesNotExist:
            raise NotFound("Автор не найден.")
        if not Follow.objects.filter(
                user=request.user,
                author=author
        ).exists():
            raise serializers.ValidationError(
                "Вы не подписаны на этого автора!"
            )
        return value

    def delete(self):
        request = self.context['request']
        author_id = self.validated_data['author_id']
        Follow.objects.filter(user=request.user, author_id=author_id).delete()


class UserCreateSerializer(BaseUserCreateSerializer):
    username = serializers.CharField(
        required=True,
        allow_blank=False,
        max_length=150,
        validators=[UnicodeUsernameValidator()]
    )

    class Meta(BaseUserCreateSerializer.Meta):
        fields = BaseUserCreateSerializer.Meta.fields + ('username',)


class SubscriptionRecipeSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()

    class Meta:
        model = Recipe
        fields = ("id", "name", "image", "cooking_time")

    def get_image(self, obj):
        if obj.image:
            return obj.image.url
        return ""


class SubscriptionSerializer(serializers.ModelSerializer):
    is_subscribed = serializers.SerializerMethodField()
    recipes = serializers.SerializerMethodField()
    recipes_count = serializers.SerializerMethodField()
    avatar = serializers.SerializerMethodField()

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

    def get_is_subscribed(self, obj):
        user = self.context["request"].user
        if user.is_anonymous:
            return False
        return user.follower.filter(author=obj).exists()

    def get_recipes(self, obj):
        request = self.context.get("request")
        limit = request.query_params.get("recipes_limit") if request else None
        recipes = obj.recipe_set.all()
        if limit is not None:
            try:
                limit = int(limit)
                if limit > 0:
                    recipes = recipes[:limit]
            except (ValueError, TypeError):
                pass
        return SubscriptionRecipeSerializer(
            recipes,
            many=True,
            context={"request": request},
        ).data

    def get_recipes_count(self, obj):
        return obj.recipe_set.count()

    def get_avatar(self, obj):
        if obj.avatar:
            return obj.avatar.url
        return None


class UserWithRecipesSerializer(serializers.ModelSerializer):
    is_subscribed = serializers.SerializerMethodField()
    avatar = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "first_name",
            "last_name",
            "email",
            "is_subscribed",
            "avatar",
        )

    def get_is_subscribed(self, obj):
        user = self.context["request"].user
        if user.is_anonymous:
            return False
        return user.follower.filter(author=obj).exists()

    def get_avatar(self, obj):
        if obj.avatar:
            return obj.avatar.url
        return ""


class UserListSerializer(serializers.ModelSerializer):
    is_subscribed = serializers.SerializerMethodField()
    avatar = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            'id',
            'username',
            'email',
            'first_name',
            'last_name',
            'is_subscribed',
            'avatar'
        )

    def get_is_subscribed(self, obj):
        user = self.context['request'].user
        if not user.is_authenticated:
            return False
        return user.follower.filter(author=obj).exists()

    def get_avatar(self, obj):
        return obj.avatar.url if obj.avatar else None


class SetAvatarSerializer(serializers.ModelSerializer):
    avatar = Base64ImageField(required=True)

    class Meta:
        model = User
        fields = ("avatar",)
