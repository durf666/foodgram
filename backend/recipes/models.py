from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
from django.db import models

from .constants import (INGREDIENT_NAME_MAX_LENGTH,
                        MEASUREMENT_UNIT_MAX_LENGTH, MIN_COOKING_TIME,
                        MIN_INGREDIENT_AMOUNT, RECIPE_NAME_MAX_LENGTH,
                        TAG_NAME_MAX_LENGTH, TAG_SLUG_MAX_LENGTH)

User = get_user_model()


class Ingredient(models.Model):
    name = models.CharField(
        max_length=INGREDIENT_NAME_MAX_LENGTH,
        verbose_name="Ingredient name",
    )
    measurement_unit = models.CharField(
        max_length=MEASUREMENT_UNIT_MAX_LENGTH,
        verbose_name="Measurement unit",
    )

    class Meta:
        verbose_name = "Ingredient"
        verbose_name_plural = "Ingredients"
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["name", "measurement_unit"],
                name="unique_ingredient"
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.measurement_unit})"


class Tag(models.Model):
    name = models.CharField(
        max_length=TAG_NAME_MAX_LENGTH,
        unique=True,
        verbose_name="Tag"
    )
    slug = models.SlugField(
        max_length=TAG_SLUG_MAX_LENGTH,
        unique=True,
        verbose_name="Slug"
    )

    class Meta:
        verbose_name = "Tag"
        verbose_name_plural = "Tags"
        ordering = ["name"]

    def __str__(self):
        return self.name


class UserRecipeRelation(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name="User",
    )
    recipe = models.ForeignKey(
        "Recipe",
        on_delete=models.CASCADE,
        verbose_name="Recipe",
    )

    class Meta:
        abstract = True
        constraints = [
            models.UniqueConstraint(
                fields=["user", "recipe"],
                name="%(app_label)s_%(class)s_user_recipe_uniq"
            )
        ]


class ShoppingCart(UserRecipeRelation):

    class Meta(UserRecipeRelation.Meta):
        verbose_name = "Shopping cart"
        verbose_name_plural = "Shopping carts"
        default_related_name = "in_shopping_carts"

    def __str__(self):
        return f"{self.user} — {self.recipe}"


class Favorite(UserRecipeRelation):

    class Meta(UserRecipeRelation.Meta):
        verbose_name = "Favorite recipe"
        verbose_name_plural = "Favorite recipes"
        default_related_name = "in_favorites"

    def __str__(self):
        return f"{self.user} — {self.recipe}"


class IngredientAmount(models.Model):
    recipe = models.ForeignKey(
        "Recipe",
        on_delete=models.CASCADE,
        related_name="ingredient_amounts",
        verbose_name="Recipe",
    )
    ingredient = models.ForeignKey(
        Ingredient,
        on_delete=models.CASCADE,
        related_name="ingredient_amounts",
        verbose_name="Ingredient",
    )
    amount = models.PositiveSmallIntegerField(
        verbose_name="Amount",
        validators=[MinValueValidator(MIN_INGREDIENT_AMOUNT)]
    )

    class Meta:
        verbose_name = "Ingredient amount"
        verbose_name_plural = "Ingredient amounts"
        constraints = [
            models.UniqueConstraint(
                fields=["recipe", "ingredient"],
                name="unique_ingredientamount"
            )
        ]

    def __str__(self):
        return f"{self.ingredient.name}: {self.amount} (в {self.recipe.name})"


class Recipe(models.Model):
    name = models.CharField(
        max_length=RECIPE_NAME_MAX_LENGTH,
        verbose_name="Recipe name"
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name="Author",
    )
    ingredients = models.ManyToManyField(
        Ingredient, through="IngredientAmount", verbose_name="Ingredients"
    )
    tags = models.ManyToManyField(Tag, verbose_name="Tags")
    image = models.ImageField(
        upload_to="recipes/images/",
        verbose_name="Image",
    )
    text = models.TextField(
        verbose_name="Description",
    )
    cooking_time = models.PositiveSmallIntegerField(
        verbose_name="Cooking time (min)",
        validators=[MinValueValidator(MIN_COOKING_TIME)],
    )
    pub_date = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Publication date",
    )

    class Meta:
        verbose_name = "Recipe"
        verbose_name_plural = "Recipes"
        ordering = ["-pub_date"]
        default_related_name = "recipes"

    def __str__(self):
        return self.name
