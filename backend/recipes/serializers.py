from django.contrib.auth import get_user_model
from drf_extra_fields.fields import Base64ImageField
from rest_framework import serializers

from .models import Ingredient, IngredientAmount, Recipe, Tag

User = get_user_model()


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ("id", "name", "slug")


class IngredientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ingredient
        fields = (
            "id",
            "name",
            "measurement_unit",
        )


class IngredientAmountSerializer(serializers.ModelSerializer):
    id = serializers.PrimaryKeyRelatedField(
        source="ingredient.id", read_only=True
    )
    name = serializers.CharField(source="ingredient.name", read_only=True)
    measurement_unit = serializers.CharField(
        source="ingredient.measurement_unit", read_only=True
    )

    class Meta:
        model = IngredientAmount
        fields = ("id", "name", "measurement_unit", "amount")


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "email", "username", "first_name", "last_name")


class RecipeTagWriteSerializer(serializers.ModelSerializer):
    """
    Сериализатор для записи тегов рецепта.
    Использует PrimaryKeyRelatedField для связи по ID
    """

    id = serializers.PrimaryKeyRelatedField(queryset=Tag.objects.all())

    class Meta:
        model = Recipe.tags.through
        fields = ("id",)


class RecipeIngredientWriteSerializer(serializers.ModelSerializer):
    """
    Сериализатор для записи ингредиентов рецепта.
    Использует PrimaryKeyRelatedField для связи по ID ингредиента.
    Пример: {"id": 1, "amount": 100}
    """

    id = serializers.PrimaryKeyRelatedField(queryset=Ingredient.objects.all())
    amount = serializers.IntegerField()

    class Meta:
        model = IngredientAmount
        fields = ("id", "amount")


class RecipeReadSerializer(serializers.ModelSerializer):
    """
    Сериализатор для чтения рецепта:
    возвращает полные объекты тегов и ингредиентов
    """

    tags = TagSerializer(many=True)
    ingredients = IngredientAmountSerializer(
        many=True,
        source="ingredient_amounts",
    )
    from users.serializers_common import UserMiniSerializer

    author = UserMiniSerializer(read_only=True)
    image = serializers.SerializerMethodField()

    def get_image(self, obj):
        if obj.image:
            return obj.image.url
        return ""  # всегда строка, даже если изображения нет

    is_favorited = serializers.SerializerMethodField()
    is_in_shopping_cart = serializers.SerializerMethodField()

    class Meta:
        model = Recipe
        fields = (
            "id",
            "tags",
            "author",
            "ingredients",
            "is_favorited",
            "is_in_shopping_cart",
            "name",
            "image",
            "text",
            "cooking_time",
        )

    def get_is_favorited(self, obj):
        user = self.context["request"].user
        if user.is_anonymous:
            return False
        return obj.in_favorites.filter(user=user).exists()

    def get_is_in_shopping_cart(self, obj):
        user = self.context["request"].user
        if user.is_anonymous:
            return False
        return obj.in_shopping_carts.filter(user=user).exists()


class RecipeWriteSerializer(serializers.ModelSerializer):
    """
    Сериализатор для записи рецепта: принимает id тегов и ингредиентов
    """

    tags = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(), many=True
    )
    ingredients = RecipeIngredientWriteSerializer(many=True)
    image = Base64ImageField()

    def validate_ingredients(self, value):
        if not value:
            raise serializers.ValidationError(
                "Поле ingredients не может быть пустым!"
            )
        ingredient_ids = []
        for ingredient in value:
            amount = ingredient.get("amount")
            if amount is None or amount < 1:
                raise serializers.ValidationError(
                    "Количество каждого ингредиента должно быть не меньше 1!"
                )
            ingr_id = ingredient.get("id")
            if ingr_id in ingredient_ids:
                raise serializers.ValidationError(
                    "Ингредиенты не должны повторяться!"
                )
            ingredient_ids.append(ingr_id)
        return value

    def validate_tags(self, value):
        if not value:
            raise serializers.ValidationError(
                "Поле tags не может быть пустым!"
            )
        tag_ids = []
        for tag in value:
            if tag in tag_ids:
                raise serializers.ValidationError(
                    "Теги не должны повторяться!"
                )
            tag_ids.append(tag)
        return value

    def validate_image(self, value):
        if not value:
            raise serializers.ValidationError(
                "Поле image не может быть пустым!"
            )
        return value

    def validate(self, attrs):
        request = self.context.get("request")
        method = getattr(request, "method", None)
        # PATCH: ingredients обязателен
        if method == "PATCH" and "ingredients" not in attrs:
            raise serializers.ValidationError(
                {"ingredients": "Поле ingredients обязательно для PATCH!"}
            )
        # PATCH: tags обязателен
        if method == "PATCH" and "tags" not in attrs:
            raise serializers.ValidationError(
                {"tags": "Поле tags обязательно для PATCH!"}
            )
        # Проверка tags
        if "tags" in attrs and not attrs["tags"]:
            raise serializers.ValidationError(
                {"tags": "Поле tags не может быть пустым!"}
            )
        # Проверка ingredients
        if "ingredients" in attrs and not attrs["ingredients"]:
            raise serializers.ValidationError(
                {"ingredients": "Поле ingredients не может быть пустым!"}
            )
        # Проверка image
        if "image" in attrs and not attrs["image"]:
            raise serializers.ValidationError(
                {"image": "Поле image не может быть пустым!"}
            )
        return attrs

    class Meta:
        model = Recipe
        fields = (
            "tags",
            "ingredients",
            "name",
            "image",
            "text",
            "cooking_time",
        )

    def create_ingredients(self, recipe, ingredients_data):
        """Создаёт связи рецепт-ингредиент"""
        for item in ingredients_data:
            IngredientAmount.objects.create(
                recipe=recipe, ingredient=item["id"], amount=item["amount"]
            )

    def create(self, validated_data):
        tags = validated_data.pop("tags", [])
        ingredients_data = validated_data.pop("ingredients", [])
        recipe = Recipe.objects.create(**validated_data)
        recipe.tags.set(tags)
        self.create_ingredients(recipe, ingredients_data)
        return recipe

    def update(self, instance, validated_data):
        tags = validated_data.pop("tags", None)
        ingredients_data = validated_data.pop("ingredients", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if tags is not None:
            instance.tags.set(tags)
        if ingredients_data is not None:
            instance.ingredient_amounts.all().delete()
            self.create_ingredients(instance, ingredients_data)
        instance.save()
        return instance


# Для обратной совместимости
RecipeSerializer = RecipeReadSerializer


class RecipeShortSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()

    class Meta:
        model = Recipe
        fields = (
            "id",
            "name",
            "image",
            "cooking_time",
        )

    def get_image(self, obj):
        if obj.image:
            return obj.image.url
        return ""
