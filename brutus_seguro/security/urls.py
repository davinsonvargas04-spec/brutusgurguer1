from django.urls import path
from . import views

urlpatterns = [
    path("login/", views.login_seguro, name="login_seguro"),
    path("2fa/verificar/", views.verificar_2fa, name="verificar_2fa"),
    path("2fa/configurar/", views.configurar_2fa, name="configurar_2fa"),
    path("2fa/desactivar/", views.desactivar_2fa, name="desactivar_2fa"),
]
