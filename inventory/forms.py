
from django import forms
from .models import Product


class ProductForm(forms.ModelForm):

    class Meta:
        model = Product
        fields = [
            "name",
            "description",
            "category",
            "quantity",
            "minimum_stock",
        ]

        widgets = {
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Nombre del producto",
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3,
                "placeholder": "Descripción del producto",
            }),
            "category": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Categoría",
            }),
            "quantity": forms.NumberInput(attrs={
                "class": "form-control",
                "min": 0,
            }),
            "minimum_stock": forms.NumberInput(attrs={
                "class": "form-control",
                "min": 0,
            }),
        }


class StockUpdateForm(forms.ModelForm):

    class Meta:
        model = Product
        fields = ["quantity"]

        widgets = {
            "quantity": forms.NumberInput(attrs={
                "class": "form-control",
                "min": 0,
            }),
        }
