
import json
from unittest.mock import patch

from django.test import TestCase
from django.contrib.auth.models import User, Group, Permission
from django.urls import reverse

from inventory.models import Product
from inventory.services.gemini_service import (
    GeminiService,
    GeminiServiceError,
)


class GeminiIntegrationTests(TestCase):

    def setUp(self):
        self.admin = User.objects.create_user(
            username="admin_test",
            password="TestPassword123"
        )

        self.operator = User.objects.create_user(
            username="operator_test",
            password="TestPassword123"
        )

        admin_group = Group.objects.create(name="Administrador")
        operator_group = Group.objects.create(name="Operador")

        permissions = Permission.objects.filter(
            content_type__app_label="inventory",
            codename__in=[
                "add_product",
                "view_product",
                "change_product",
                "delete_product",
                "update_stock",
            ],
        )

        admin_group.permissions.set(permissions)

        operator_group.permissions.set(
            permissions.filter(
                codename__in=["view_product", "update_stock"]
            )
        )

        self.admin.groups.add(admin_group)
        self.operator.groups.add(operator_group)

        self.url = reverse("product_ai_suggest")

    @patch("inventory.views.GeminiService.suggest_product")
    def test_admin_can_request_ai_suggestions(self, mock_suggest):
        mock_suggest.return_value = {
            "category": "Periféricos",
            "description": "Teclado mecánico inalámbrico."
        }

        self.client.force_login(self.admin)

        response = self.client.post(
            self.url,
            data=json.dumps({"name": "Teclado mecánico"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["category"], "Periféricos")
        self.assertEqual(
            response.json()["description"],
            "Teclado mecánico inalámbrico."
        )

        mock_suggest.assert_called_once_with("Teclado mecánico")
        self.assertEqual(Product.objects.count(), 0)

    def test_operator_cannot_request_ai_suggestions(self):
        self.client.force_login(self.operator)

        response = self.client.post(
            self.url,
            data=json.dumps({"name": "Teclado mecánico"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 403)

    def test_anonymous_user_cannot_request_ai_suggestions(self):
        response = self.client.post(
            self.url,
            data=json.dumps({"name": "Teclado mecánico"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 302)

    def test_empty_product_name_is_rejected(self):
        self.client.force_login(self.admin)

        response = self.client.post(
            self.url,
            data=json.dumps({"name": "   "}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json())

    def test_product_name_over_150_characters_is_rejected(self):
        self.client.force_login(self.admin)

        response = self.client.post(
            self.url,
            data=json.dumps({"name": "A" * 151}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json())

    @patch("inventory.views.GeminiService.suggest_product")
    def test_gemini_service_unavailable(self, mock_suggest):
        mock_suggest.side_effect = GeminiServiceError(
            "No fue posible obtener sugerencias de inteligencia artificial."
        )

        self.client.force_login(self.admin)

        response = self.client.post(
            self.url,
            data=json.dumps({"name": "Teclado mecánico"}),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 503)
        self.assertIn("error", response.json())

    @patch("inventory.services.gemini_service.genai.Client")
    def test_invalid_gemini_json_is_rejected(self, mock_client):
        mock_client.return_value.models.generate_content.return_value.text = (
            "Esto no es un JSON válido"
        )

        with self.settings(
            GEMINI_API_KEY="test-api-key",
            GEMINI_MODEL="gemini-3.5-flash-lite",
        ):
            with self.assertRaises(GeminiServiceError):
                GeminiService.suggest_product("Teclado mecánico")

    @patch("inventory.services.gemini_service.genai.Client")
    def test_empty_gemini_category_is_rejected(self, mock_client):
        mock_client.return_value.models.generate_content.return_value.text = (
            '{"category": "", "description": "Teclado inalámbrico."}'
        )

        with self.settings(
            GEMINI_API_KEY="test-api-key",
            GEMINI_MODEL="gemini-3.5-flash-lite",
        ):
            with self.assertRaises(GeminiServiceError):
                GeminiService.suggest_product("Teclado mecánico")

    def test_non_object_json_is_rejected(self):
        self.client.force_login(self.admin)

        response = self.client.post(
            self.url,
            data=json.dumps(["Teclado mecánico"]),
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json())
