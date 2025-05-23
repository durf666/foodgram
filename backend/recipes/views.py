from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.pagination import LimitOffsetPagination
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework import status

from .filters import RecipeFilter
from .models import (
    Favorite,
    Ingredient,
    IngredientAmount,
    Recipe,
    ShoppingCart,
    Tag,
)
from .permissions import IsAuthorOrReadOnly
from .serializers import (
    IngredientSerializer,
    RecipeReadSerializer,
    RecipeShortSerializer,
    RecipeWriteSerializer,
    TagSerializer,
)


class TagViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    pagination_class = None


class IngredientViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Ingredient.objects.all()
    serializer_class = IngredientSerializer
    pagination_class = None

    def get_queryset(self):
        queryset = Ingredient.objects.all()
        name = self.request.query_params.get("name")
        if name:
            queryset = queryset.filter(name__startswith=name)
        return queryset


class RecipeViewSet(viewsets.ModelViewSet):
    queryset = Recipe.objects.all()
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]
    filter_backends = [DjangoFilterBackend]
    filterset_class = RecipeFilter
    pagination_class = LimitOffsetPagination

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user

        is_favorited = self.request.query_params.get('is_favorited')
        if is_favorited in ('1', 'true', 'True'):
            if user.is_authenticated:
                queryset = queryset.filter(in_favorites__user=user)
            else:
                queryset = queryset.none()

        is_in_shopping_cart = self.request.query_params.get(
            'is_in_shopping_cart')
        if is_in_shopping_cart in ('1', 'true', 'True'):
            if user.is_authenticated:
                queryset = queryset.filter(in_shopping_carts__user=user)
            else:
                queryset = queryset.none()

        return queryset

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        read_serializer = RecipeReadSerializer(
            serializer.instance, context={'request': request}
        )
        headers = self.get_success_headers(serializer.data)
        return Response(
            read_serializer.data,
            status=status.HTTP_201_CREATED,
            headers=headers,
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(
            instance,
            data=request.data,
            partial=partial,
        )
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        read_serializer = RecipeReadSerializer(
            serializer.instance,
            context={'request': request},
        )
        return Response(read_serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["get"], url_path="get-link")
    def get_short_link(self, request, pk=None):
        recipe = self.get_object()
        short_link = f"https://foodgram.example.org/s/{recipe.id}"
        return Response({"short-link": short_link}, status=status.HTTP_200_OK)

    def get_serializer_class(self):
        if self.action in ("list", "retrieve"):
            return RecipeReadSerializer
        return RecipeWriteSerializer

    @action(
        detail=True,
        methods=["post"],
        permission_classes=[IsAuthenticatedOrReadOnly],
    )
    def favorite(self, request, pk=None):
        recipe = self.get_object()
        from .serializers import FavoriteActionSerializer
        serializer = FavoriteActionSerializer(
            data={},
            context={
                'request': request,
                'recipe': recipe,
                'action': 'add',
            }
        )
        serializer.is_valid(raise_exception=True)
        Favorite.objects.create(user=request.user, recipe=recipe)
        recipe_serializer = RecipeShortSerializer(
            recipe,
            context={"request": request},
        )
        return Response(
            recipe_serializer.data,
            status=status.HTTP_201_CREATED,
        )

    @favorite.mapping.delete
    def remove_from_favorite(self, request, pk=None):
        recipe = self.get_object()
        from .serializers import FavoriteActionSerializer
        serializer = FavoriteActionSerializer(
            data={},
            context={
                'request': request,
                'recipe': recipe,
                'action': 'remove',
            }
        )
        serializer.is_valid(raise_exception=True)
        Favorite.objects.filter(user=request.user, recipe=recipe).delete()
        return Response(
            {"success": "Рецепт удалён из избранного."},
            status=status.HTTP_204_NO_CONTENT,
        )

    @action(
        detail=True,
        methods=["post"],
        permission_classes=[IsAuthenticatedOrReadOnly],
    )
    def shopping_cart(self, request, pk=None):
        recipe = self.get_object()
        from .serializers import ShoppingCartActionSerializer
        serializer = ShoppingCartActionSerializer(
            data={},
            context={
                'request': request,
                'recipe': recipe,
                'action': 'add',
            }
        )
        serializer.is_valid(raise_exception=True)
        ShoppingCart.objects.create(user=request.user, recipe=recipe)
        recipe_serializer = RecipeShortSerializer(
            recipe,
            context={"request": request},
        )
        return Response(
            recipe_serializer.data,
            status=status.HTTP_201_CREATED,
        )

    @shopping_cart.mapping.delete
    def remove_from_shopping_cart(self, request, pk=None):
        recipe = self.get_object()
        from .serializers import ShoppingCartActionSerializer
        serializer = ShoppingCartActionSerializer(
            data={},
            context={
                'request': request,
                'recipe': recipe,
                'action': 'remove',
            }
        )
        serializer.is_valid(raise_exception=True)
        ShoppingCart.objects.filter(user=request.user, recipe=recipe).delete()
        return Response(
            {"success": "Рецепт удалён из списка покупок."},
            status=status.HTTP_204_NO_CONTENT,
        )

    @action(
        detail=False,
        methods=["get"],
        permission_classes=[IsAuthenticatedOrReadOnly],
    )
    def download_shopping_cart(self, request):
        user = request.user
        ingredients = IngredientAmount.objects.filter(
            recipe__in=ShoppingCart.objects.filter(user=user).values_list(
                "recipe", flat=True
            )
        ).select_related("ingredient")
        shopping_dict = {}
        for item in ingredients:
            name = item.ingredient.name
            unit = item.ingredient.measurement_unit
            key = (name, unit)
            shopping_dict[key] = shopping_dict.get(key, 0) + item.amount
        lines = [
            f"{name} ({unit}) — {amount}"
            for (name, unit), amount in shopping_dict.items()
        ]
        content = "\n".join(lines)
        from django.http import HttpResponse

        response = HttpResponse(
            content,
            content_type="text/plain",
        )
        response["Content-Disposition"] = (
            'attachment; filename="shopping_cart.txt"'
        )
        return response
