from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsAdminOrReadOnly(BasePermission):
    """Разрешение: чтение доступно всем, запись — только staff."""

    def has_permission(self, request, view):
        return (
            request.method in SAFE_METHODS
            or bool(request.user and request.user.is_staff)
        )

    def has_object_permission(self, request, view, obj):
        """Объектные права: чтение доступно всем, запись — только staff."""
        if request.method in SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_staff)
