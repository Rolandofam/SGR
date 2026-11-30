from rest_framework import permissions


class IsAdminOrReadOnly(permissions.BasePermission):
    """
    Permite acceso de lectura a cualquier usuario autenticado.
    Solo administradores pueden crear, actualizar o eliminar.
    """

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return request.user and request.user.is_authenticated
        return request.user and request.user.is_staff


class IsAdminUser(permissions.BasePermission):
    """
    Solo permite acceso a usuarios administradores (staff).
    """

    def has_permission(self, request, view):
        return request.user and request.user.is_staff


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Permite edición solo al propietario del objeto.
    """

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.pk_usuario == request.user.pk_usuario
