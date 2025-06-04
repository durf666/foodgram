from django.contrib import admin
from django.contrib.auth import get_user_model

from .models import Ingredient, Recipe, Tag

User = get_user_model()


@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = ('name', 'measurement_unit')
    search_fields = ('name__icontains',)
    list_per_page = 20


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    list_per_page = 20


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ('name', 'author', 'favorites_count')  # Name and author
    search_fields = ('name__icontains', 'author__username')  # Search
    list_filter = ('tags',)  # Filter by tags
    filter_horizontal = ('tags',)  # Convenient tag selection
    list_per_page = 20

    def favorites_count(self, obj):
        return obj.in_favorites.count()  # Number in favorites
    favorites_count.short_description = 'In favorites'

    def save_model(self, request, obj, form, change):
        if not obj.ingredientamount_set.exists():
            from django.core.exceptions import ValidationError
            raise ValidationError('A recipe must have at least one ingredient!')
        super().save_model(request, obj, form, change)
