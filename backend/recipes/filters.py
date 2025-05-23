import django_filters
from django.contrib.auth import get_user_model

from .models import Recipe, Tag

User = get_user_model()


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
    is_favorited = django_filters.BooleanFilter(method="filter_is_favorited")
    is_in_shopping_cart = django_filters.BooleanFilter(
        method="filter_is_in_shopping_cart"
    )

    class Meta:
        model = Recipe
        fields = ["author", "tags", "is_favorited", "is_in_shopping_cart"]

    def filter_is_favorited(self, queryset, name, value):
        print("[Кейт-лог] Вызван filter_is_favorited, value=", value)
        user = getattr(self.request, "user", None)
        if not user or not user.is_authenticated:
            return queryset.none()
        if str(value) in ["1", "true", "True", "yes"]:
            return queryset.filter(in_favorites__user=user)
        return queryset

    def filter_is_in_shopping_cart(self, queryset, name, value):
        print("[Кейт-лог] Вызван filter_is_in_shopping_cart, value=", value)
        user = getattr(self.request, "user", None)
        if not user or not user.is_authenticated:
            return queryset.none()
        if str(value) in ["1", "true", "True", "yes"]:
            return queryset.filter(in_shopping_carts__user=user)
        return queryset
