from django.contrib import admin
from django.contrib.auth import get_user_model

from .models import Ingredient, Recipe, Tag

User = get_user_model()


# Настройки для ингредиентов
@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = ('name', 'measurement_unit')  # Название и единицы измерения
    search_fields = ('name__icontains',)  # Регистронезависимый поиск
    list_per_page = 20


# Настройки для тегов
@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    list_per_page = 20


# Настройки для рецептов
@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ('name', 'author', 'favorites_count')  # Название и автор
    search_fields = ('name__icontains', 'author__username')  # Поиск
    list_filter = ('tags',)  # Фильтрация по тегам
    filter_horizontal = ('tags',)  # Удобный выбор тегов
    list_per_page = 20

    def favorites_count(self, obj):
        return obj.in_favorites.count()  # Число в избранном
    favorites_count.short_description = 'В избранном'
