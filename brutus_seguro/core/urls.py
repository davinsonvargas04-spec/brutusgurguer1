from django.contrib.auth.views import LogoutView
from django.urls import path
from django.views.generic import RedirectView

from .views import (
    api_productos,
    healthz,
    home,
    producto_crear,
    producto_editar,
    producto_eliminar,
    producto_lista,
    producto_reporte,
    robots_txt,
    venta_crear,
    venta_editar,
    venta_eliminar,
    venta_lista,
)

urlpatterns = [
    path("healthz/", healthz, name="healthz"),
    path("robots.txt", robots_txt, name="robots_txt"),
    path("", home, name="home"),
    # El login real es solo /seguridad/login/ (2FA + bloqueo). Esto evita acceso paralelo.
    path(
        "login/",
        RedirectView.as_view(pattern_name="login_seguro", permanent=False),
        name="login",
    ),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("productos/", producto_lista, name="producto_lista"),
    path("productos/nuevo/", producto_crear, name="producto_crear"),
    path("productos/<int:pk>/editar/", producto_editar, name="producto_editar"),
    path("productos/<int:pk>/eliminar/", producto_eliminar, name="producto_eliminar"),
    path("productos/reporte/", producto_reporte, name="producto_reporte"),
    path("api/productos/", api_productos, name="api_productos"),
    path("ventas/", venta_lista, name="venta_lista"),
    path("ventas/nueva/", venta_crear, name="venta_crear"),
    path("ventas/<int:pk>/editar/", venta_editar, name="venta_editar"),
    path("ventas/<int:pk>/eliminar/", venta_eliminar, name="venta_eliminar"),
]
