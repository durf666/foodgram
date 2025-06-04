from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.forms.models import BaseInlineFormSet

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


class IngredientAmountInlineFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        count = 0
        for form in self.forms:
            if form.cleaned_data and not form.cleaned_data.get('DELETE'):
                count += 1
        if count == 0:
            raise ValidationError(
                'Recipe must have at least one '
                'ingredient!'
            )


class IngredientAmountInline(admin.TabularInline):
    model = IngredientAmount
    extra = 1
    formset = IngredientAmountInlineFormSet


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
