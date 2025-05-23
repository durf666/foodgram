from django.contrib.auth.validators import UnicodeUsernameValidator
from djoser.serializers import (
    TokenCreateSerializer as BaseTokenCreateSerializer,
)
from djoser.serializers import (
    UserCreateSerializer as BaseUserCreateSerializer,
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

        if Follow.objects.filter(user=user, author=author).exists():
            raise serializers.ValidationError("Уже подписан.")

        return value

class UnsubscribeSerializer(serializers.Serializer):
    author_id = serializers.IntegerField()

    def validate_author_id(self, value):
        user = self.context['request'].user
        try:
            author = User.objects.get(pk=value)
        except User.DoesNotExist:
            raise NotFound("Автор не найден.")

        follow = Follow.objects.filter(user=user, author=author)
        if not follow.exists():
            raise serializers.ValidationError("Вы не были подписаны.")

        return value


# Вопрос для ревьювера:
# 
# Я пробовал убрать этот кастомный UserCreateSerializer, чтобы оставить только дефолтный djoser.
# Но тогда регистрация пользователей через /api/users/ падает с ошибкой 400 ("Unable to create account."),
# потому что поле username становится невалидным или отсутствует в сериализаторе Djoser.
# 
# Как правильно переписать/настроить код, чтобы регистрация работала без этого кастомного сериализатора,
# учитывая, что у меня кастомная модель User с обязательным username?
# 
# Буду рад совету по более элегантному решению!
class UserCreateSerializer(BaseUserCreateSerializer):
    username = serializers.CharField(
        required=True,
        allow_blank=False,
        max_length=150,
        validators=[UnicodeUsernameValidator()],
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
        return SubscriptionRecipeSerializer(recipes, many=True, context={"request": request}).data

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
        print("[Кейт-отладка] UserListSerializer реально используется Djoser!")

        if user.is_anonymous:
            return False
        return user.follower.filter(author=obj).exists()

    def get_avatar(self, obj):
        if obj.avatar:
            return obj.avatar.url
        return None




class SetAvatarSerializer(serializers.ModelSerializer):
    avatar = Base64ImageField(required=True)

    class Meta:
        model = User
        fields = ("avatar",)


