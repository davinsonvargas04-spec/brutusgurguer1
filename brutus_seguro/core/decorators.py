from functools import wraps

from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.shortcuts import redirect


def staff_required(view_func):
    """Exige sesión iniciada y cuenta staff; si no, aviso y vuelta al inicio."""

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        if not request.user.is_staff:
            messages.warning(
                request,
                "Solo el personal autorizado puede usar esta sección.",
            )
            return redirect("home")
        return view_func(request, *args, **kwargs)

    return wrapper
