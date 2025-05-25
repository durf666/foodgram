from django.http import HttpResponse
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.pagination import LimitOffsetPagination
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from .filters import IngredientSearchFilter, RecipeFilter
from .models import (Favorite, Ingredient, IngredientAmount, Recipe,
                     ShoppingCart, Tag)
from .permissions import IsAuthorOrReadOnly
from .serializers import (FavoriteActionSerializer, IngredientSerializer,
                          RecipeReadSerializer, RecipeShortSerializer,
                          RecipeWriteSerializer, ShoppingCartActionSerializer,
                          TagSerializer)


class TagViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    pagination_class = None


class IngredientViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Ingredient.objects.all()
    serializer_class = IngredientSerializer
    pagination_class = None
    filter_backends = [IngredientSearchFilter]
    # Фильтрация через кастомный IngredientSearchFilter


class RecipeViewSet(viewsets.ModelViewSet):
    queryset = Recipe.objects.all()
    permission_classes = [IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]
    filter_backends = [DjangoFilterBackend]
    filterset_class = RecipeFilter
    pagination_class = LimitOffsetPagination

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user

        # Проверяем параметр is_favorited
        is_favorited = self.request.query_params.get('is_favorited')
        if is_favorited in ('1', 'true', 'True'):
            if user.is_authenticated:
                queryset = queryset.filter(in_favorites__user=user)
            else:
                queryset = queryset.none()

        # Проверяем параметр is_in_shopping_cart
        is_in_shopping_cart = self.request.query_params.get(
            'is_in_shopping_cart'
        )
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
        # Используем build_absolute_uri для генерации абсолютного URL
        base_url = request.build_absolute_uri('/')
        base_url = base_url.rstrip('/')
        short_link = (
            f"{base_url}/"
            f"recipes/{recipe.id}/"
        )
        return Response({"short-link": short_link}, status=status.HTTP_200_OK)

    def get_serializer_class(self):
        if self.action in ("list", "retrieve"):
            return RecipeReadSerializer
        return RecipeWriteSerializer

    def _add_to_collection(
            self,
            request,
            pk,
            model_class,
            serializer_class,
            success_message
    ):
        recipe = self.get_object()
        serializer = serializer_class(
            data={},
            context={
                'request': request,
                'recipe': recipe,
                'action': 'add',
            }
        )
        serializer.is_valid(raise_exception=True)
        model_class.objects.create(user=request.user, recipe=recipe)
        recipe_serializer = RecipeShortSerializer(
            recipe,
            context={"request": request},
        )
        return Response(
            recipe_serializer.data,
            status=status.HTTP_201_CREATED,
        )

    def _remove_from_collection(
            self,
            request,
            pk,
            model_class,
            serializer_class,
            success_message
    ):
        recipe = self.get_object()
        serializer = serializer_class(
            data={},
            context={
                'request': request,
                'recipe': recipe,
                'action': 'remove',
            }
        )
        serializer.is_valid(raise_exception=True)
        model_class.objects.filter(user=request.user, recipe=recipe).delete()
        return Response(
            {"success": success_message},
            status=status.HTTP_204_NO_CONTENT,
        )

    @action(
        detail=True,
        methods=["post"],
        permission_classes=[IsAuthenticatedOrReadOnly],
    )
    def favorite(self, request, pk=None):
        return self._add_to_collection(
            request,
            pk,
            Favorite,
            FavoriteActionSerializer,
            "Рецепт добавлен в избранное."
        )

    @favorite.mapping.delete
    def remove_from_favorite(self, request, pk=None):
        return self._remove_from_collection(
            request,
            pk,
            Favorite,
            FavoriteActionSerializer,
            "Рецепт удалён из избранного."
        )

    @action(
        detail=True,
        methods=["post"],
        permission_classes=[IsAuthenticatedOrReadOnly],
    )
    def shopping_cart(self, request, pk=None):
        return self._add_to_collection(
            request,
            pk,
            ShoppingCart,
            ShoppingCartActionSerializer,
            "Рецепт добавлен в список покупок."
        )

    @shopping_cart.mapping.delete
    def remove_from_shopping_cart(self, request, pk=None):
        return self._remove_from_collection(
            request,
            pk,
            ShoppingCart,
            ShoppingCartActionSerializer,
            "Рецепт удалён из списка покупок."
        )

    @action(
        detail=False,
        methods=["get"],
        permission_classes=[IsAuthenticatedOrReadOnly],
    )
    def download_shopping_cart(self, request):
        from django.db.models import Sum
        user = request.user
        ingredients = IngredientAmount.objects.filter(
            recipe__in=ShoppingCart.objects.filter(user=user).values_list(
                "recipe", flat=True
            )
        ).values(
            'ingredient__name',
            'ingredient__measurement_unit'
        ).annotate(
            total_amount=Sum('amount')
        ).order_by('ingredient__name')
        lines = [
            f"{item['ingredient__name']} "
            f"({item['ingredient__measurement_unit']}) — "
            f"{item['total_amount']}"
            for item in ingredients
        ]
        content = "\n".join(lines)
        response = HttpResponse(
            content,
            content_type="text/plain",
        )
        response["Content-Disposition"] = (
            'attachment; '
            'filename="shopping_cart.txt"'
        )
        return response
