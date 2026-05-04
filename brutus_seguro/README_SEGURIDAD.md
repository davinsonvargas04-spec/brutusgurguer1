# 🔐 Implementación de Seguridad para Admins — Brutus Burger

## Qué se implementó

Se creó la app `security/` con tres mecanismos de seguridad para administradores:

---

## 1. Contraseñas largas y complejas

**Archivo:** `security/validators.py`

Se creó el validador `ValidadorContrasenaAdmin` que exige:

| Regla | Detalle |
|---|---|
| Longitud mínima | 12 caracteres |
| Mayúsculas | Al menos 1 letra mayúscula |
| Minúsculas | Al menos 1 letra minúscula |
| Números | Al menos 1 dígito |
| Caracteres especiales | Al menos 1 símbolo `!@#$%^&*...` |

Se agrega en `settings.py` en `AUTH_PASSWORD_VALIDATORS` como primer validador,
antes de los validadores estándar de Django. Aplica automáticamente al crear
o cambiar contraseñas de admin desde el panel o la consola.

---

## 2. Bloqueo de cuenta tras intentos fallidos

**Archivos:** `security/models.py` → clase `IntentoLogin`
**Vista:** `security/views.py` → función `login_seguro`

Cómo funciona:

1. Cada vez que un usuario falla el login, se incrementa su contador en `IntentoLogin`.
2. Al llegar a **5 intentos fallidos**, la cuenta se bloquea **15 minutos**.
3. Durante el bloqueo, el sistema informa cuántos minutos quedan.
4. Al iniciar sesión correctamente, el contador se reinicia.
5. Los administradores del sistema pueden desbloquear cuentas manualmente
   desde el panel de Django Admin → **"Intentos de login"** → acción *"Desbloquear cuenta"*.

Constantes configurables en `IntentoLogin`:
```python
MAX_INTENTOS = 5        # cambiar aquí para ajustar el límite
MINUTOS_BLOQUEO = 15    # cambiar aquí para ajustar la duración
```

---

## 3. Autenticación de dos factores (2FA - TOTP)

**Archivos:** `security/models.py` → clase `Perfil2FA`
**Librería:** `pyotp` + `qrcode`

Compatible con **Google Authenticator**, **Authy**, **Microsoft Authenticator**.

### Flujo de login con 2FA activo:

```
Usuario ingresa usuario/contraseña
        ↓
¿Credenciales correctas?
        ↓ Sí
¿Tiene 2FA activo?
  ↓ No → login directo
  ↓ Sí → redirige a /seguridad/2fa/verificar/
              ↓
         Ingresa código TOTP (6 dígitos)
              ↓ correcto → login completo
```

### Cómo activar 2FA (para el admin):

1. Iniciar sesión normalmente.
2. Ir a **🛡️ 2FA** en la barra de navegación (o `/seguridad/2fa/configurar/`).
3. Escanear el código QR con la app autenticadora.
4. Ingresar el código generado para confirmar.
5. ¡Listo! El próximo login pedirá el código TOTP.

---

## Instalación

```bash
# 1. Instalar dependencias nuevas
pip install pyotp "qrcode[svg]"

# 2. Crear las tablas en la base de datos
python manage.py migrate

# 3. Arrancar el servidor
python manage.py runserver
```

## Estructura de archivos nuevos

```
security/
├── __init__.py
├── admin.py          ← registro en panel admin
├── forms.py          ← formularios de login seguro y 2FA
├── models.py         ← IntentoLogin + Perfil2FA
├── urls.py           ← rutas /seguridad/...
├── validators.py     ← ValidadorContrasenaAdmin
├── views.py          ← login_seguro, verificar_2fa, configurar_2fa
└── migrations/
    └── 0001_initial.py

templates/security/
├── login_seguro.html
├── verificar_2fa.html
└── configurar_2fa.html
```

## Cambios en archivos existentes

| Archivo | Qué cambió |
|---|---|
| `brutus_django/settings.py` | Agrega `security` a `INSTALLED_APPS`, actualiza `AUTH_PASSWORD_VALIDATORS`, cambia `LOGIN_URL`, agrega configuración de sesión segura |
| `brutus_django/urls.py` | Incluye `security.urls` en `/seguridad/` |
| `templates/base.html` | Agrega enlace 🛡️ 2FA en nav para usuarios `is_staff` |
| `requirements.txt` | Agrega `pyotp` y `qrcode[svg]` |
