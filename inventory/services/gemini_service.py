
import json
import logging

from django.conf import settings
from google import genai
from google.genai import types


logger = logging.getLogger(__name__)


class GeminiServiceError(Exception):
    """Error controlado durante la generación de sugerencias."""


class GeminiService:

    @staticmethod
    def suggest_product(name):
        if not settings.GEMINI_API_KEY:
            raise GeminiServiceError("El servicio de IA no está configurado.")

        client = genai.Client(
            api_key=settings.GEMINI_API_KEY,
            http_options=types.HttpOptions(timeout=15000),
        )

        prompt = f"""
        Analiza el siguiente nombre de producto: {name}

        Sugiere una categoría apropiada y una descripción breve.
        No inventes especificaciones técnicas que no puedas deducir.

        Devuelve exclusivamente un JSON con estas claves:
        {{
            "category": "categoría del producto",
            "description": "descripción breve"
        }}
        """

        try:
            response = client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.2,
                    max_output_tokens=300,
                ),
            )

            if not response.text:
                raise GeminiServiceError("Gemini no devolvió contenido.")

            data = json.loads(response.text)

            category = data.get("category")
            description = data.get("description")

            if not isinstance(category, str) or not category.strip():
                raise GeminiServiceError("La categoría generada no es válida.")

            if not isinstance(description, str) or not description.strip():
                raise GeminiServiceError("La descripción generada no es válida.")

            category = category.strip()
            description = description.strip()

            if len(category) > 100 or len(description) > 500:
                raise GeminiServiceError("La respuesta supera los límites permitidos.")

            return {
                "category": category,
                "description": description,
            }

        except GeminiServiceError:
            raise

        except Exception as error:
            logger.exception("Error al comunicarse con Gemini.")
            raise GeminiServiceError(
                "No fue posible obtener sugerencias de inteligencia artificial."
            ) from error
