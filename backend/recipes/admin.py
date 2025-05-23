from django.contrib import admin

from .models import Ingredient, Recipe, Tag


class RecipeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'favorites_count')

    def favorites_count(self, obj):
        return obj.in_favorites.count()
    favorites_count.short_description = 'В избранном'


admin.site.register(Ingredient)
admin.site.register(Tag)
admin.site.register(Recipe, RecipeAdmin)
