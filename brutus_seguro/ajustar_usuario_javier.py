"""
Uso (solo entorno local / pruebas):
  .\\.venv\\Scripts\\python.exe ajustar_usuario_javier.py

Deja usuario 'javier', contraseña '123456', staff y superusuario.
Borra este archivo después si no quieres dejarlo en el repo.
"""
import os
import sys

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "brutus_django.settings")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()


def main():
    u = User.objects.filter(username="javier").first()
    if not u:
        u = (
            User.objects.filter(is_superuser=True).order_by("id").first()
            or User.objects.order_by("id").first()
        )
        if u:
            u.username = "javier"
            if not u.email:
                u.email = "javier@localhost"
        else:
            u = User(
                username="javier",
                email="javier@localhost",
                is_staff=True,
                is_superuser=True,
            )

    u.set_password("123456")
    u.is_staff = True
    u.is_superuser = True
    u.save()
    print("Listo. Usuario: javier | Contrasena: 123456")


if __name__ == "__main__":
    main()
