from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    IngredientDetailView,
    IngredientListView,
    RecipeViewSet,
    TagDetailView,
    TagListView,
)

router = DefaultRouter()
router.register(r"recipes", RecipeViewSet, basename="recipe")

urlpatterns = [
    path("tags/", TagListView.as_view(), name="tag-list"),
    path("tags/<int:pk>/", TagDetailView.as_view(), name="tag-detail"),
    path("ingredients/", IngredientListView.as_view(), name="ingredient-list"),
    path(
        "ingredients/<int:pk>/",
        IngredientDetailView.as_view(),
        name="ingredient-detail",
    ),
    path("", include(router.urls)),
]
