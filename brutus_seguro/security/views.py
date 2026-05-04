from datetime import datetime, timedelta
from io import BytesIO

import qrcode
import qrcode.image.svg
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import IntentoLogin, Perfil2FA
from .forms import LoginSeguroForm, Verificar2FAForm, Configurar2FAForm


# ──── Helper ────────────────────────────────────
def solo_admin(user):
    return user.is_active and user.is_staff


# ──────────────────────────────────────────────
# LOGIN CON BLOQUEO DE CUENTA + INICIO DE 2FA
# ──────────────────────────────────────────────
def login_seguro(request):
    """
    Vista de login para administradores.
    Paso 1: valida usuario/contraseña y registra intentos.
    Paso 2: si el usuario tiene 2FA activo, redirige a verificación.
    """
    if request.user.is_authenticated:
        return redirect("home")

    form = LoginSeguroForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        username = form.cleaned_data["username"]
        password = form.cleaned_data["password"]

        from django.contrib.auth.models import User
        try:
            user_obj = User.objects.get(username=username)
        except User.DoesNotExist:
            messages.error(request, "Usuario o contraseña incorrectos.")
            return render(request, "security/login_seguro.html", {"form": form})

        # ── Verificar bloqueo ──
        intento, _ = IntentoLogin.objects.get_or_create(usuario=user_obj)
        if intento.esta_bloqueado():
            tiempo_restante = intento.bloqueado_hasta - timezone.now()
            minutos = int(tiempo_restante.total_seconds() // 60) + 1
            messages.error(
                request,
                f"Cuenta bloqueada por demasiados intentos fallidos. "
                f"Intenta de nuevo en {minutos} minuto(s).",
            )
            return render(request, "security/login_seguro.html", {"form": form})

        # ── Autenticar credenciales ──
        user = authenticate(request, username=username, password=password)

        if user is None:
            intento.registrar_fallo()
            restantes = IntentoLogin.MAX_INTENTOS - intento.intentos_fallidos
            if restantes > 0:
                messages.error(
                    request,
                    f"Usuario o contraseña incorrectos. "
                    f"Te quedan {restantes} intento(s) antes de ser bloqueado.",
                )
            else:
                messages.error(
                    request,
                    f"Cuenta bloqueada por {IntentoLogin.MINUTOS_BLOQUEO} minutos "
                    "debido a múltiples intentos fallidos.",
                )
            return render(request, "security/login_seguro.html", {"form": form})

        # ── Credenciales OK ──
        intento.registrar_exito()

        # Verificar si tiene 2FA activo
        perfil_2fa, _ = Perfil2FA.objects.get_or_create(usuario=user)
        if perfil_2fa.activo:
            # Guardar en sesión para el paso 2
            request.session["usuario_2fa_pendiente"] = user.pk
            request.session["usuario_2fa_ts"] = timezone.now().isoformat()
            return redirect("verificar_2fa")

        # Sin 2FA: login directo
        login(request, user)
        messages.success(request, f"Bienvenido, {user.username}.")
        return redirect("home")

    return render(request, "security/login_seguro.html", {"form": form})


# ──────────────────────────────────────────────
# PASO 2: VERIFICAR CÓDIGO 2FA
# ──────────────────────────────────────────────
def verificar_2fa(request):
    """Pide el código TOTP al usuario que ya pasó la primera etapa."""
    user_pk = request.session.get("usuario_2fa_pendiente")
    if not user_pk:
        return redirect("login_seguro")

    ts_str = request.session.get("usuario_2fa_ts")
    max_wait = getattr(settings, "SEGURIDAD_2FA_MAX_SEGUNDOS", 600)
    if not ts_str:
        request.session.pop("usuario_2fa_pendiente", None)
        messages.warning(request, "Sesión de verificación inválida. Inicia sesión de nuevo.")
        return redirect("login_seguro")
    try:
        started = datetime.fromisoformat(ts_str)
        if timezone.is_naive(started):
            started = timezone.make_aware(started, timezone.get_current_timezone())
    except (TypeError, ValueError):
        request.session.pop("usuario_2fa_pendiente", None)
        request.session.pop("usuario_2fa_ts", None)
        messages.warning(request, "Sesión de verificación inválida. Inicia sesión de nuevo.")
        return redirect("login_seguro")
    if timezone.now() - started > timedelta(seconds=max_wait):
        request.session.pop("usuario_2fa_pendiente", None)
        request.session.pop("usuario_2fa_ts", None)
        messages.warning(
            request,
            "El tiempo para ingresar el código 2FA expiró. Inicia sesión de nuevo.",
        )
        return redirect("login_seguro")

    from django.contrib.auth.models import User
    try:
        user = User.objects.get(pk=user_pk)
    except User.DoesNotExist:
        return redirect("login_seguro")

    form = Verificar2FAForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        codigo = form.cleaned_data["codigo"]
        perfil_2fa = user.perfil_2fa

        if perfil_2fa.verificar_codigo(codigo):
            # Limpiar sesión temporal
            del request.session["usuario_2fa_pendiente"]
            request.session.pop("usuario_2fa_ts", None)
            login(request, user)
            messages.success(request, f"Bienvenido, {user.username}. Autenticación exitosa.")
            return redirect("home")
        else:
            messages.error(request, "Código incorrecto o expirado. Inténtalo de nuevo.")

    return render(request, "security/verificar_2fa.html", {"form": form, "usuario": user.username})


# ──────────────────────────────────────────────
# CONFIGURAR / ACTIVAR 2FA
# ──────────────────────────────────────────────
@login_required
@user_passes_test(solo_admin)
def configurar_2fa(request):
    """
    El admin escanea el QR con su app (Google Authenticator, Authy, etc.)
    y confirma con un código para activar 2FA.
    """
    perfil_2fa, _ = Perfil2FA.objects.get_or_create(usuario=request.user)

    # Generar nueva clave si no existe o si se pide reset
    if not perfil_2fa.clave_secreta or request.GET.get("reset"):
        perfil_2fa.generar_clave()

    # Generar imagen QR en memoria (SVG inline)
    uri = perfil_2fa.uri_qr()
    img = qrcode.make(uri, image_factory=qrcode.image.svg.SvgImage)
    buffer = BytesIO()
    img.save(buffer)
    qr_svg = buffer.getvalue().decode("utf-8")

    form = Configurar2FAForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        codigo = form.cleaned_data["codigo"]
        totp = perfil_2fa.obtener_totp()

        if totp.verify(codigo, valid_window=1):
            perfil_2fa.activo = True
            perfil_2fa.configurado_en = timezone.now()
            perfil_2fa.save()
            messages.success(
                request,
                "✅ Autenticación de dos factores activada correctamente."
            )
            return redirect("home")
        else:
            messages.error(request, "Código incorrecto. Asegúrate de escanear el QR correctamente.")

    return render(
        request,
        "security/configurar_2fa.html",
        {
            "form": form,
            "qr_svg": qr_svg,
            "clave_manual": perfil_2fa.clave_secreta,
            "ya_activo": perfil_2fa.activo,
        },
    )


# ──────────────────────────────────────────────
# DESACTIVAR 2FA
# ──────────────────────────────────────────────
@login_required
@user_passes_test(solo_admin)
@require_POST
def desactivar_2fa(request):
    """Desactiva 2FA para el usuario autenticado."""
    password = request.POST.get("password", "")
    if not request.user.check_password(password):
        messages.error(
            request,
            "Contraseña incorrecta. El 2FA no se desactivó.",
        )
        return redirect("configurar_2fa")

    perfil_2fa, _ = Perfil2FA.objects.get_or_create(usuario=request.user)
    perfil_2fa.activo = False
    perfil_2fa.clave_secreta = ""
    perfil_2fa.save()
    messages.warning(request, "⚠️ Autenticación de dos factores desactivada.")
    return redirect("configurar_2fa")
