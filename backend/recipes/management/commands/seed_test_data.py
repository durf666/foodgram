# backend/recipes/management/commands/seed_foodgram_test_data.py

import base64
import random

from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand

from recipes.models import Ingredient, IngredientAmount, Recipe, Tag

User = get_user_model()


class Command(BaseCommand):
    help = "Засеять базу тестовыми данными для Foodgram " "(Кейт style!)"

    def handle(self, *args, **kwargs):
        # 1. Users
        user, _ = User.objects.get_or_create(
            username="vasya",
            email="vasya@example.com",
            first_name="Вася",
            last_name="Пупкин",
        )
        user.set_password("testpass123")
        user.save()
        self.stdout.write(
            self.style.SUCCESS(
                (
                    "Пользователь {} успешно создан и "
                    "добавлен в базу данных.".format(user.username)
                )
            )
        )

        # 2. Tags
        tags = []
        for name, slug, color in [
            ("Завтрак", "breakfast", "#E26C2D"),
            ("Обед", "lunch", "#49B64E"),
            ("Ужин", "dinner", "#8775D2"),
        ]:
            tag, created = Tag.objects.get_or_create(
                slug=slug,
                defaults={"name": name, "color": color},
            )
            if not created and tag.name != name:
                tag.name = name
                tag.save()
            tags.append(tag)
            self.stdout.write(
                self.style.SUCCESS(
                    f"Создан тег: {tag.name} "
                    f"(slug: {tag.slug}, "
                    f"color: {tag.color})"
                )
            )

        # 3. Ingredients
        ingredients = []
        for name, unit in [
            ("Картофель", "кг"),
            ("Молоко", "л"),
            ("Яйцо", "шт"),
        ]:
            ing, _ = Ingredient.objects.get_or_create(
                name=name,
                measurement_unit=unit,
            )
            ingredients.append(ing)
            self.stdout.write(
                self.style.SUCCESS(
                    f"Создан ингредиент: {ing.name} "
                    f"({ing.measurement_unit})"
                )
            )
        self.stdout.write(self.style.SUCCESS("Ингредиенты созданы!"))

        # 4. Recipes
        for i in range(1, 4):
            recipe, _ = Recipe.objects.get_or_create(
                name=f"Тестовый рецепт {i}",
                author=user,
                text=(
                    f"Описание рецепта {i} — от Кейт! "
                    "Это длинное описание, разбитое на несколько строк."
                ),
                cooking_time=random.randint(10, 60),
            )
            # Картинка-заглушка (1x1 px png)
            img_data = (
                "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCA"
                "QAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO7z7v8"
                "AAAAASUVORK5CYII="
            )
            recipe.image.save(
                f"test{i}.png",
                ContentFile(base64.b64decode(img_data)),
                save=True,
            )
            recipe.tags.set(tags[: random.randint(1, 3)])
            recipe.save()
            # IngredientAmount
            for ing in ingredients[: random.randint(1, 3)]:
                IngredientAmount.objects.get_or_create(
                    recipe=recipe, ingredient=ing, amount=random.randint(1, 5)
                )
        self.stdout.write(self.style.SUCCESS("Тестовые рецепты созданы!"))

        self.stdout.write(
            self.style.SUCCESS("База засеяна ламповыми тестовыми данными!")
        )
