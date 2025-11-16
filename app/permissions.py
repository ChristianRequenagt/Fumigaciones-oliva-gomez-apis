from rest_framework import permissions

class IsRole(permissions.BasePermission):
    """
    Permite acceso solo a los usuarios con el rol especificado.
        permission_classes = [IsRole.with_role('Administrador')]
    O para múltiples roles:
        permission_classes = [IsRole.with_any_role(['Administrador', 'Fumigador'])]
    """
    allowed_roles = None

    def has_permission(self, request, view):
        user = request.user
        return (
            hasattr(user, 'rol') and 
            getattr(user.rol, 'rol_name', None) in self.allowed_roles
        )

    @classmethod
    def with_role(cls, role_name):
        class CustomRolePermission(cls):
            allowed_roles = [role_name]
        return CustomRolePermission

    @classmethod
    def with_any_role(cls, role_names):
        class CustomRolePermission(cls):
            allowed_roles = role_names
        return CustomRolePermission