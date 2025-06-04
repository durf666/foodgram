from django.contrib import admin
from django.contrib.auth import get_user_model

from .models import Ingredient, IngredientAmount, Recipe, Tag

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


class IngredientAmountInline(admin.TabularInline):
    model = IngredientAmount
    extra = 1


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ('name', 'author', 'favorites_count')  # Name and author
    search_fields = ('name__icontains', 'author__username')  # Search
    list_filter = ('tags',)  # Filter by tags
    filter_horizontal = ('tags',)  # Convenient tag selection
    list_per_page = 20
    inlines = [IngredientAmountInline]

    def favorites_count(self, obj):
        return obj.in_favorites.count()  # Number in favorites
    favorites_count.short_description = 'In favorites'

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        recipe = form.instance
        if recipe.ingredientamount_set.count() == 0:
            from django.core.exceptions import ValidationError
            raise ValidationError('Recipe must have at least one ingredient!')
