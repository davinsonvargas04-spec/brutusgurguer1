from django.contrib import admin
from .models import IntentoLogin, Perfil2FA


@admin.register(IntentoLogin)
class IntentoLoginAdmin(admin.ModelAdmin):
    list_display = ("usuario", "intentos_fallidos", "bloqueado_hasta", "ultimo_intento")
    list_filter = ("bloqueado_hasta",)
    search_fields = ("usuario__username",)
    readonly_fields = ("usuario", "intentos_fallidos", "bloqueado_hasta", "ultimo_intento")
    actions = ["desbloquear_cuenta"]

    @admin.action(description="Desbloquear cuenta(s) seleccionadas")
    def desbloquear_cuenta(self, request, queryset):
        queryset.update(intentos_fallidos=0, bloqueado_hasta=None)
        self.message_user(request, "Cuentas desbloqueadas correctamente.")


@admin.register(Perfil2FA)
class Perfil2FAAdmin(admin.ModelAdmin):
    list_display = ("usuario", "activo", "configurado_en")
    list_filter = ("activo",)
    search_fields = ("usuario__username",)
    readonly_fields = ("clave_secreta", "configurado_en")
