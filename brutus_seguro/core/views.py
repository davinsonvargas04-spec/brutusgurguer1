from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Sum
from django.db.models.functions import TruncMonth
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from django.db.models.deletion import ProtectedError

from .decorators import staff_required
from .forms import ProductoForm, VentaForm
from .models import Categoria, Producto, Venta
from .utils import cuantizar_dinero

PAGE_SIZE = 15


@login_required
def home(request):
    productos = (
        Producto.objects.filter(disponible=True)
        .select_related("categoria")
        .order_by("-creado_en")[:6]
    )
    categorias = Categoria.objects.order_by("nombre")

    estadisticas = None
    if request.user.is_staff:
        hoy = timezone.localdate()
        inicio_mes = hoy.replace(day=1)
        ventas_hoy = Venta.objects.filter(fecha_venta=hoy).aggregate(
            n=Count("id"),
            total=Sum("total"),
        )
        ventas_mes = Venta.objects.filter(fecha_venta__gte=inicio_mes).aggregate(
            n=Count("id"),
            total=Sum("total"),
        )
        estadisticas = {
            "productos_total": Producto.objects.count(),
            "productos_disponibles": Producto.objects.filter(disponible=True).count(),
            "ventas_hoy_count": ventas_hoy["n"] or 0,
            "ventas_hoy_total": cuantizar_dinero(ventas_hoy["total"]),
            "ventas_mes_count": ventas_mes["n"] or 0,
            "ventas_mes_total": cuantizar_dinero(ventas_mes["total"]),
        }

    return render(
        request,
        "home.html",
        {
            "productos": productos,
            "categorias": categorias,
            "estadisticas": estadisticas,
        },
    )


@staff_required
def producto_lista(request):
    qs = Producto.objects.select_related("categoria").order_by("-creado_en")
    paginator = Paginator(qs, PAGE_SIZE)
    page = paginator.get_page(request.GET.get("page"))
    return render(
        request,
        "productos/lista.html",
        {
            "productos": page,
            "paginator": paginator,
            "page_obj": page,
            "extra_query": "",
        },
    )


@staff_required
def producto_crear(request):
    if request.method == "POST":
        form = ProductoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Producto creado correctamente.")
            return redirect("producto_lista")
    else:
        form = ProductoForm()
    return render(request, "productos/form.html", {"form": form, "titulo": "Nuevo producto"})


@staff_required
def producto_editar(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == "POST":
        form = ProductoForm(request.POST, instance=producto)
        if form.is_valid():
            form.save()
            messages.success(request, "Producto actualizado correctamente.")
            return redirect("producto_lista")
    else:
        form = ProductoForm(instance=producto)
    return render(request, "productos/form.html", {"form": form, "titulo": "Editar producto"})


@staff_required
def producto_eliminar(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    ventas_count = producto.ventas.count()

    if request.method == "POST":
        if ventas_count > 0:
            messages.error(
                request,
                "No se puede eliminar este producto porque tiene ventas registradas. "
                "Puedes marcarlo como «no disponible» en editar producto para ocultarlo del menú.",
            )
            return redirect("producto_lista")
        try:
            producto.delete()
        except ProtectedError:
            messages.error(
                request,
                "No se pudo eliminar el producto (hay datos vinculados). "
                "Marca el producto como no disponible en su lugar.",
            )
            return redirect("producto_lista")
        messages.success(request, "Producto eliminado.")
        return redirect("producto_lista")

    return render(
        request,
        "productos/eliminar.html",
        {"producto": producto, "ventas_count": ventas_count},
    )


@staff_required
def producto_reporte(request):
    productos = Producto.objects.select_related("categoria")
    reporte = productos.values("categoria__nombre").annotate(total=Count("id")).order_by("-total")
    resumen = productos.aggregate(total_productos=Count("id"), precio_promedio=Avg("precio"))
    filtro_dia = request.GET.get("dia", "").strip()
    filtro_mes = request.GET.get("mes", "").strip()
    ventas = Venta.objects.select_related("producto").order_by("-fecha_venta", "-id")

    if filtro_dia:
        ventas = ventas.filter(fecha_venta=filtro_dia)
    elif filtro_mes:
        try:
            year_str, month_str = filtro_mes.split("-")
            ventas = ventas.filter(fecha_venta__year=int(year_str), fecha_venta__month=int(month_str))
        except ValueError:
            messages.error(request, "Formato de mes invalido. Usa AAAA-MM.")

    ganancias = ventas.aggregate(total_ganancias=Sum("total"), total_ventas=Count("id"))
    ganancias = {
        "total_ganancias": cuantizar_dinero(ganancias["total_ganancias"]),
        "total_ventas": ganancias["total_ventas"] or 0,
    }
    resumen = {
        "total_productos": resumen["total_productos"] or 0,
        "precio_promedio": cuantizar_dinero(resumen["precio_promedio"]),
    }
    ganancias_mes_raw = (
        Venta.objects.annotate(mes=TruncMonth("fecha_venta"))
        .values("mes")
        .annotate(total=Sum("total"))
        .order_by("-mes")[:6]
    )
    ganancias_mes = [
        {**fila, "total": cuantizar_dinero(fila.get("total"))} for fila in ganancias_mes_raw
    ]
    return render(
        request,
        "productos/reporte.html",
        {
            "reporte": reporte,
            "resumen": resumen,
            "ganancias": ganancias,
            "ventas_filtradas": ventas[:25],
            "filtro_dia": filtro_dia,
            "filtro_mes": filtro_mes,
            "ganancias_mes": ganancias_mes,
        },
    )


@login_required
def api_productos(request):
    q = request.GET.get("q", "").strip()
    categoria_id = request.GET.get("categoria", "").strip()
    productos = Producto.objects.filter(disponible=True).select_related("categoria")
    if q:
        productos = productos.filter(nombre__icontains=q)
    if categoria_id.isdigit():
        productos = productos.filter(categoria_id=int(categoria_id))
    data = [
        {
            "id": p.id,
            "nombre": p.nombre,
            "descripcion": p.descripcion,
            "precio": str(p.precio),
            "imagen_url": p.imagen_url,
            "categoria": p.categoria.nombre if p.categoria else "Sin categoria",
        }
        for p in productos.order_by("nombre")
    ]
    return JsonResponse({"productos": data})


@staff_required
def venta_lista(request):
    qs = Venta.objects.select_related("producto").order_by("-fecha_venta", "-id")
    desde = request.GET.get("desde", "").strip()
    hasta = request.GET.get("hasta", "").strip()
    if desde and hasta and desde > hasta:
        messages.error(request, "La fecha 'desde' no puede ser posterior a 'hasta'.")
    else:
        if desde:
            qs = qs.filter(fecha_venta__gte=desde)
        if hasta:
            qs = qs.filter(fecha_venta__lte=hasta)

    paginator = Paginator(qs, PAGE_SIZE)
    page = paginator.get_page(request.GET.get("page"))
    filtros_qs = {}
    if desde:
        filtros_qs["desde"] = desde
    if hasta:
        filtros_qs["hasta"] = hasta
    extra_query = ("&" + urlencode(filtros_qs)) if filtros_qs else ""

    return render(
        request,
        "ventas/lista.html",
        {
            "ventas": page,
            "paginator": paginator,
            "page_obj": page,
            "filtro_desde": desde,
            "filtro_hasta": hasta,
            "extra_query": extra_query,
        },
    )


def _precios_por_queryset_productos(form):
    ids = list(form.fields["producto"].queryset.values_list("pk", flat=True))
    if not ids:
        return {}
    return {
        str(p.pk): str(p.precio)
        for p in Producto.objects.filter(pk__in=ids).only("id", "precio")
    }


@staff_required
def venta_crear(request):
    if request.method == "POST":
        form = VentaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Venta registrada correctamente.")
            return redirect("venta_lista")
    else:
        form = VentaForm()

    precios_catalogo = _precios_por_queryset_productos(form)
    return render(
        request,
        "ventas/form.html",
        {
            "form": form,
            "titulo": "Registrar venta",
            "es_edicion": False,
            "precios_catalogo": precios_catalogo,
        },
    )


@staff_required
def venta_editar(request, pk):
    venta = get_object_or_404(Venta.objects.select_related("producto"), pk=pk)
    if request.method == "POST":
        form = VentaForm(request.POST, instance=venta)
        if form.is_valid():
            form.save()
            messages.success(request, "Venta actualizada correctamente.")
            return redirect("venta_lista")
    else:
        form = VentaForm(instance=venta)

    precios_catalogo = _precios_por_queryset_productos(form)
    return render(
        request,
        "ventas/form.html",
        {
            "form": form,
            "titulo": "Editar venta",
            "es_edicion": True,
            "precios_catalogo": precios_catalogo,
        },
    )


@staff_required
def venta_eliminar(request, pk):
    venta = get_object_or_404(Venta.objects.select_related("producto"), pk=pk)
    if request.method == "POST":
        venta.delete()
        messages.success(request, "Venta eliminada.")
        return redirect("venta_lista")
    return render(request, "ventas/eliminar.html", {"venta": venta})


def custom_404(request, exception):
    return render(request, "errors/404.html", status=404)


def custom_500(request):
    return render(request, "errors/500.html", status=500)


def robots_txt(request):
    body = "User-agent: *\nDisallow: /admin/\nDisallow: /seguridad/\nAllow: /\n"
    return HttpResponse(body, content_type="text/plain; charset=utf-8")


def healthz(request):
    """Comprobación de vida para Render / balanceadores (sin auth)."""
    return HttpResponse("ok", content_type="text/plain; charset=utf-8")
