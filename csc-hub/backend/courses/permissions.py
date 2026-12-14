from rest_framework.permissions import BasePermission


class CanContribute(BasePermission):
    message = 'Only contributors and admins can do this.'

    def has_permission(self, request, view):
        u = request.user
        return bool(u and u.is_authenticated and u.can_contribute)
