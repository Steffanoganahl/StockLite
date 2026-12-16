
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    ProductViewSet,
    dashboard,
    product_create,
    product_edit,
    product_delete,
    stock_update,
    product_ai_suggest,
)

router = DefaultRouter()
router.register("products", ProductViewSet, basename="products")

urlpatterns = [
    path("", dashboard, name="dashboard"),
    path("products/new/", product_create, name="product_create"),
    path("products/<int:pk>/edit/", product_edit, name="product_edit"),
    path("products/<int:pk>/delete/", product_delete, name="product_delete"),
    path("products/<int:pk>/stock/", stock_update, name="stock_update"),
    path("products/ai-suggest/", product_ai_suggest, name="product_ai_suggest"),
]

urlpatterns += [
    path("api/", include(router.urls)),
]
