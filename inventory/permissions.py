from rest_framework.permissions import BasePermission


class ProductPermission(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user or not user.is_authenticated:
            return False

        if user.is_superuser:
            return True

        permission_map = {
            "list": "view_product",
            "retrieve": "view_product",
            "create": "add_product",
            "update": "change_product",
            "partial_update": "change_product",
            "destroy": "delete_product",
            "update_stock": "update_stock",
        }

        required_permission = permission_map.get(
            getattr(view, "action", None)
        )

        return (
            required_permission is not None
            and user.has_perm(
                f"inventory.{required_permission}"
            )
        )