# Brutus Burger FYM

Aplicacion Full Stack construida con Django para la gestion y visualizacion de productos de Brutus Burger.

## Tecnologias usadas

- Python 3
- Django 5
- SQLite
- HTML5, CSS3, JavaScript (Fetch API)

## Funcionalidades principales

- Autenticacion por login/logout.
- Arquitectura MVT (Model, View, Template).
- CRUD completo de productos (crear, listar, editar, eliminar).
- Registro de ventas para calcular ganancias.
- Modulo de consulta y visualizacion:
  - busqueda dinamica por nombre
  - filtro por categoria
  - reporte de ganancias por dia y por mes
  - resumen de ventas y ganancias mensuales
- Integracion con Django Admin para control interno.
- Validaciones del lado servidor (Django Forms) y cliente (JavaScript).
- Manejo basico de errores 404 y 500.

## Instalacion y ejecucion

1. Instalar dependencias:

```bash
pip install -r requirements.txt
```

2. Ejecutar migraciones:

```bash
python manage.py makemigrations
python manage.py migrate
```

3. Crear usuario administrador:

```bash
python manage.py createsuperuser
```

4. Ejecutar servidor:

```bash
python manage.py runserver
```

## Rutas principales

- `/login/` -> inicio de sesion
- `/` -> landing de Brutus Burger
- `/productos/` -> gestion CRUD web de productos
- `/productos/reporte/` -> reportes de productos
- `/ventas/` -> listado de ventas
- `/ventas/nueva/` -> registro de ventas
- `/admin/` -> panel de administracion

## Configuracion de entorno

Este proyecto usa SQLite por defecto.
Si deseas conectar otra base de datos, puedes guiarte con `.env.example`.
