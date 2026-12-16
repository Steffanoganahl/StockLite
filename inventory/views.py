
import json

from django.db import models
from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Product
from .serializers import ProductSerializer, StockUpdateSerializer
from .permissions import ProductPermission
from .forms import ProductForm, StockUpdateForm
from .services.gemini_service import GeminiService, GeminiServiceError


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all().order_by("id")
    serializer_class = ProductSerializer
    permission_classes = [ProductPermission]

    @action(detail=True, methods=["patch"], url_path="stock")
    def update_stock(self, request, pk=None):
        product = self.get_object()
        serializer = StockUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product.quantity = serializer.validated_data["quantity"]
        product.save(update_fields=["quantity", "updated_at"])

        return Response(
            ProductSerializer(product).data,
            status=status.HTTP_200_OK,
        )


@login_required
def dashboard(request):
    products = Product.objects.all().order_by("name")
    total_products = products.count()

    low_stock_products = products.filter(
        quantity__lte=models.F("minimum_stock")
    )
    low_stock_count = low_stock_products.count()

    context = {
        "products": products,
        "total_products": total_products,
        "low_stock_count": low_stock_count,
        "low_stock_products": low_stock_products,
    }

    return render(request, "inventory/dashboard.html", context)


@login_required
@permission_required("inventory.add_product", raise_exception=True)
def product_create(request):
    if request.method == "POST":
        form = ProductForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Producto creado correctamente.")
            return redirect("dashboard")
    else:
        form = ProductForm()

    return render(
        request,
        "inventory/product_form.html",
        {"form": form, "title": "Nuevo producto"},
    )


@login_required
@permission_required("inventory.change_product", raise_exception=True)
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)

    if request.method == "POST":
        form = ProductForm(request.POST, instance=product)

        if form.is_valid():
            form.save()
            messages.success(request, "Producto actualizado correctamente.")
            return redirect("dashboard")
    else:
        form = ProductForm(instance=product)

    return render(
        request,
        "inventory/product_form.html",
        {"form": form, "title": "Editar producto"},
    )


@login_required
@permission_required("inventory.delete_product", raise_exception=True)
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)

    if request.method == "POST":
        product.delete()
        messages.success(request, "Producto eliminado correctamente.")
        return redirect("dashboard")

    return render(
        request,
        "inventory/product_confirm_delete.html",
        {"product": product},
    )


@login_required
@permission_required("inventory.update_stock", raise_exception=True)
def stock_update(request, pk):
    product = get_object_or_404(Product, pk=pk)

    if request.method == "POST":
        form = StockUpdateForm(request.POST, instance=product)

        if form.is_valid():
            form.save()
            messages.success(request, "Stock actualizado correctamente.")
            return redirect("dashboard")
    else:
        form = StockUpdateForm(instance=product)

    return render(
        request,
        "inventory/stock_form.html",
        {"form": form, "product": product},
    )


@login_required
@permission_required("inventory.add_product", raise_exception=True)
@require_POST
def product_ai_suggest(request):
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse(
            {"error": "La solicitud contiene datos JSON inválidos."},
            status=400,
        )

    if not isinstance(data, dict):
        return JsonResponse(
            {"error": "El contenido JSON debe ser un objeto."},
            status=400,
        )

    name = data.get("name")

    if not isinstance(name, str) or not name.strip():
        return JsonResponse(
            {"error": "Debes ingresar un nombre de producto."},
            status=400,
        )

    name = name.strip()

    if len(name) > 150:
        return JsonResponse(
            {"error": "El nombre no puede superar los 150 caracteres."},
            status=400,
        )

    try:
        suggestions = GeminiService.suggest_product(name)
        return JsonResponse(suggestions, status=200)

    except GeminiServiceError as error:
        return JsonResponse(
            {"error": str(error)},
            status=503,
        )
