from django.contrib import admin
from django.utils.html import format_html

from .models import Categoria, Producto, Venta

admin.site.site_header = "Brutus Burger - Administracion"
admin.site.site_title = "Brutus Burger Admin"
admin.site.index_title = "Panel de gestion"


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nombre",)
    search_fields = ("nombre",)


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "categoria", "preview_mini", "precio", "disponible", "creado_en")
    list_filter = ("disponible", "creado_en", "categoria")
    search_fields = ("nombre", "descripcion", "categoria__nombre")
    list_editable = ("precio", "disponible")
    readonly_fields = ("preview_imagen",)
    fields = (
        "nombre",
        "descripcion",
        "precio",
        "categoria",
        "imagen_url",
        "preview_imagen",
        "disponible",
    )

    def preview_imagen(self, obj):
        if not obj or not obj.imagen_url:
            return "Pega un link de imagen y guarda para ver la vista previa."
        return format_html(
            '<img src="{}" alt="{}" style="max-height:220px;border-radius:8px;" />',
            obj.imagen_url,
            obj.nombre,
        )

    preview_imagen.short_description = "Vista previa"

    def preview_mini(self, obj):
        if not obj.imagen_url:
            return "-"
        return format_html(
            '<img src="{}" alt="{}" style="height:46px;width:46px;object-fit:cover;border-radius:6px;" />',
            obj.imagen_url,
            obj.nombre,
        )

    preview_mini.short_description = "Imagen"


@admin.register(Venta)
class VentaAdmin(admin.ModelAdmin):
    list_display = ("producto", "cantidad", "precio_unitario", "total", "fecha_venta")
    list_filter = ("fecha_venta", "producto")
    search_fields = ("producto__nombre",)
