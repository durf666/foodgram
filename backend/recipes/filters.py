import django_filters
from django.contrib.auth import get_user_model
from rest_framework.filters import SearchFilter

from .models import Recipe, Tag

User = get_user_model()


class IngredientSearchFilter(SearchFilter):
    search_param = 'name'

    def filter_queryset(self, request, queryset, view):
        value = request.query_params.get(self.search_param)
        if value:
            return queryset.filter(name__startswith=value)
        return queryset


class RecipeFilter(django_filters.FilterSet):
    tags = django_filters.ModelMultipleChoiceFilter(
        field_name="tags__slug",
        to_field_name="slug",
        queryset=Tag.objects.all(),
    )
    name = django_filters.CharFilter(
        field_name="name",
        lookup_expr="icontains",
    )
    author = django_filters.ModelChoiceFilter(queryset=User.objects.all())
    is_favorited = django_filters.BooleanFilter(
        method='filter_is_favorited',
        label='В избранном'
    )
    is_in_shopping_cart = django_filters.BooleanFilter(
        method='filter_is_in_shopping_cart',
        label='В корзине'
    )

    class Meta:
        model = Recipe
        fields = ["author", "tags", "is_favorited", "is_in_shopping_cart"]

    def filter_is_favorited(self, queryset, name, value):
        user = getattr(self.request, "user", None)

        if not user or not user.is_authenticated:
            return queryset.none()

        if value in (True, 'true', 'True', '1', 1):
            return queryset.filter(in_favorites__user=user)
        return queryset

    def filter_is_in_shopping_cart(self, queryset, name, value):
        user = getattr(self.request, "user", None)

        if not user or not user.is_authenticated:
            return queryset.none()

        if value in (True, 'true', 'True', '1', 1):
            return queryset.filter(in_shopping_carts__user=user)
        return queryset
