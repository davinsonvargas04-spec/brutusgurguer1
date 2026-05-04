import pyotp
from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone


# ──────────────────────────────────────────────
# 1. BLOQUEO DE CUENTA
# Guarda cuántos intentos fallidos lleva un admin
# ──────────────────────────────────────────────
class IntentoLogin(models.Model):
    """Rastrea intentos de inicio de sesión fallidos por usuario."""

    usuario = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="intento_login",
    )
    intentos_fallidos = models.PositiveSmallIntegerField(default=0)
    bloqueado_hasta = models.DateTimeField(null=True, blank=True)
    ultimo_intento = models.DateTimeField(null=True, blank=True)

    MAX_INTENTOS = 5          # bloquear después de 5 fallos
    MINUTOS_BLOQUEO = 15      # bloqueo dura 15 minutos

    class Meta:
        verbose_name = "Intento de login"
        verbose_name_plural = "Intentos de login"

    def __str__(self):
        return f"{self.usuario.username} – {self.intentos_fallidos} intentos"

    def esta_bloqueado(self):
        """Devuelve True si la cuenta sigue en período de bloqueo."""
        if self.bloqueado_hasta and timezone.now() < self.bloqueado_hasta:
            return True
        return False

    def registrar_fallo(self):
        """Incrementa el contador; bloquea si supera el límite."""
        # Si el bloqueo anterior ya expiró, reiniciamos
        if self.bloqueado_hasta and timezone.now() >= self.bloqueado_hasta:
            self.intentos_fallidos = 0
            self.bloqueado_hasta = None

        self.intentos_fallidos += 1
        self.ultimo_intento = timezone.now()

        if self.intentos_fallidos >= self.MAX_INTENTOS:
            self.bloqueado_hasta = timezone.now() + timezone.timedelta(
                minutes=self.MINUTOS_BLOQUEO
            )
        self.save()

    def registrar_exito(self):
        """Limpia el contador al iniciar sesión correctamente."""
        self.intentos_fallidos = 0
        self.bloqueado_hasta = None
        self.ultimo_intento = timezone.now()
        self.save()


# ──────────────────────────────────────────────
# 2. AUTENTICACIÓN DE DOS FACTORES (2FA)
# Guarda la clave TOTP secreta de cada admin
# ──────────────────────────────────────────────
class Perfil2FA(models.Model):
    """Almacena la clave TOTP para autenticación en dos pasos."""

    usuario = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="perfil_2fa",
    )
    clave_secreta = models.CharField(max_length=64, blank=True, default="")
    activo = models.BooleanField(default=False)
    configurado_en = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Perfil 2FA"
        verbose_name_plural = "Perfiles 2FA"

    def __str__(self):
        estado = "activado" if self.activo else "desactivado"
        return f"2FA {estado} – {self.usuario.username}"

    def generar_clave(self):
        """Crea una nueva clave TOTP aleatoria (base32)."""
        self.clave_secreta = pyotp.random_base32()
        self.activo = False  # hay que volver a confirmar
        self.save()
        return self.clave_secreta

    def obtener_totp(self):
        """Devuelve el objeto TOTP listo para verificar o generar URI."""
        return pyotp.TOTP(self.clave_secreta)

    def verificar_codigo(self, codigo):
        """Comprueba si el código de 6 dígitos es válido (±30 s de margen)."""
        if not self.clave_secreta or not self.activo:
            return False
        totp = self.obtener_totp()
        return totp.verify(codigo, valid_window=1)

    def uri_qr(self, nombre_app="BrutusBurger"):
        """Devuelve el URI otpauth:// para generar el código QR."""
        totp = self.obtener_totp()
        return totp.provisioning_uri(
            name=self.usuario.email or self.usuario.username,
            issuer_name=nombre_app,
        )
