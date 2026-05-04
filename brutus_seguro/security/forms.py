from django import forms


class LoginSeguroForm(forms.Form):
    username = forms.CharField(
        label="Usuario",
        max_length=150,
        widget=forms.TextInput(
            attrs={"class": "input", "placeholder": "Tu usuario", "autofocus": True}
        ),
    )
    password = forms.CharField(
        label="Contraseña",
        strip=False,
        widget=forms.PasswordInput(
            attrs={"class": "input", "placeholder": "Tu contraseña"}
        ),
    )


class Verificar2FAForm(forms.Form):
    codigo = forms.CharField(
        label="Código de verificación",
        max_length=6,
        min_length=6,
        widget=forms.TextInput(
            attrs={
                "class": "input",
                "placeholder": "123456",
                "inputmode": "numeric",
                "autocomplete": "one-time-code",
                "autofocus": True,
            }
        ),
        help_text="Ingresa el código de 6 dígitos de tu app autenticadora.",
    )

    def clean_codigo(self):
        codigo = self.cleaned_data["codigo"].strip()
        if not codigo.isdigit():
            raise forms.ValidationError("El código debe contener solo números.")
        return codigo


class Configurar2FAForm(forms.Form):
    codigo = forms.CharField(
        label="Confirmar código",
        max_length=6,
        min_length=6,
        widget=forms.TextInput(
            attrs={
                "class": "input",
                "placeholder": "123456",
                "inputmode": "numeric",
                "autocomplete": "one-time-code",
            }
        ),
        help_text="Escanea el QR con tu app y escribe el código generado para confirmar.",
    )

    def clean_codigo(self):
        codigo = self.cleaned_data["codigo"].strip()
        if not codigo.isdigit():
            raise forms.ValidationError("El código debe contener solo números.")
        return codigo
