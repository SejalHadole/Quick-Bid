from django.core.exceptions import PermissionDenied


def role_required(role):
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            if request.user.role not in role:
                raise PermissionDenied
            return view_func(request, *args, **kwargs)

        return wrapper
    return decorator
