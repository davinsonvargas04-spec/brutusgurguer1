import re

from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _


# ──────────────────────────────────────────────
# 1. CONTRASEÑAS LARGAS Y COMPLEJAS
# Validador personalizado para administradores
# ──────────────────────────────────────────────
class ValidadorContrasenaAdmin:
    """
    Exige que las contraseñas de admin cumplan:
      • Mínimo 12 caracteres
      • Al menos 1 mayúscula
      • Al menos 1 minúscula
      • Al menos 1 número
      • Al menos 1 carácter especial  (!@#$%^&* ...)
    """

    LONGITUD_MINIMA = 12

    def validate(self, password, user=None):
        errores = []

        if len(password) < self.LONGITUD_MINIMA:
            errores.append(
                _(f"La contraseña debe tener al menos {self.LONGITUD_MINIMA} caracteres.")
            )

        if not re.search(r"[A-Z]", password):
            errores.append(_("La contraseña debe contener al menos una letra mayúscula."))

        if not re.search(r"[a-z]", password):
            errores.append(_("La contraseña debe contener al menos una letra minúscula."))

        if not re.search(r"\d", password):
            errores.append(_("La contraseña debe contener al menos un número."))

        if not re.search(r"[!@#$%^&*()\-_=+\[\]{};:'\",.<>?/\\|`~]", password):
            errores.append(
                _("La contraseña debe contener al menos un carácter especial (!@#$%^&*...).")
            )

        if errores:
            raise ValidationError(errores)

    def get_help_text(self):
        return _(
            f"Tu contraseña debe tener al menos {self.LONGITUD_MINIMA} caracteres, "
            "una mayúscula, una minúscula, un número y un carácter especial."
        )
