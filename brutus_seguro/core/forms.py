from django import forms
from django.db.models import Q
from django.utils import timezone

from .models import Producto, Venta


class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = ["categoria", "nombre", "descripcion", "precio", "imagen_url", "disponible"]
        widgets = {
            "categoria": forms.Select(attrs={"class": "input"}),
            "nombre": forms.TextInput(attrs={"class": "input", "placeholder": "Nombre del producto"}),
            "descripcion": forms.Textarea(
                attrs={"class": "input", "rows": 4, "placeholder": "Describe ingredientes o sabores"}
            ),
            "precio": forms.NumberInput(attrs={"class": "input", "step": "0.01", "min": "0"}),
            "imagen_url": forms.URLInput(
                attrs={
                    "class": "input",
                    "placeholder": "https://...jpg",
                    "id": "id_imagen_url",
                }
            ),
            "disponible": forms.CheckboxInput(attrs={"class": "checkbox"}),
        }

    def clean_nombre(self):
        nombre = self.cleaned_data["nombre"].strip()
        if len(nombre) < 3:
            raise forms.ValidationError("El nombre debe tener al menos 3 caracteres.")
        return nombre

    def clean_precio(self):
        precio = self.cleaned_data["precio"]
        if precio <= 0:
            raise forms.ValidationError("El precio debe ser mayor a 0.")
        return precio


class VentaForm(forms.ModelForm):
    class Meta:
        model = Venta
        fields = ["producto", "cantidad", "precio_unitario", "fecha_venta"]
        widgets = {
            "producto": forms.Select(attrs={"class": "input", "id": "id_producto"}),
            "cantidad": forms.NumberInput(attrs={"class": "input", "min": "1"}),
            "precio_unitario": forms.NumberInput(
                attrs={"class": "input", "step": "0.01", "min": "0", "id": "id_precio_unitario"}
            ),
            "fecha_venta": forms.DateInput(attrs={"class": "input", "type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk and self.instance.producto_id:
            qs = (
                Producto.objects.filter(
                    Q(disponible=True) | Q(pk=self.instance.producto_id)
                )
                .distinct()
                .order_by("nombre")
            )
        else:
            qs = Producto.objects.filter(disponible=True).order_by("nombre")
        self.fields["producto"].queryset = qs
        self.fields["producto"].empty_label = "Selecciona un producto"

    def clean(self):
        cleaned = super().clean()
        producto = cleaned.get("producto")
        if producto and not producto.disponible:
            if (
                self.instance.pk
                and self.instance.producto_id == producto.pk
            ):
                return cleaned
            self.add_error(
                "producto",
                "Este producto está marcado como no disponible; elige otro producto.",
            )
        return cleaned

    def clean_cantidad(self):
        cantidad = self.cleaned_data["cantidad"]
        if cantidad <= 0:
            raise forms.ValidationError("La cantidad debe ser mayor a 0.")
        return cantidad

    def clean_fecha_venta(self):
        fecha_venta = self.cleaned_data["fecha_venta"]
        if fecha_venta > timezone.localdate():
            raise forms.ValidationError("La fecha de venta no puede ser futura.")
        return fecha_venta
