# StockLite – Sistema de Gestión de Inventario

Aplicación web para la gestión de productos y control de inventario, desarrollada con Django, Django REST Framework y PostgreSQL. Incorpora autenticación, permisos por roles y sugerencias de productos mediante inteligencia artificial con Google Gemini.

## Tecnologías utilizadas

- Python 3.14.7
- Django
- Django REST Framework
- PostgreSQL
- Django ORM
- Django Templates y Bootstrap 5
- Simple JWT
- Google Gemini API
- Git y GitHub

## Funcionalidades

- Autenticación de usuarios.
- Gestión de productos (crear, consultar, editar y eliminar).
- Control de cantidades y niveles mínimos de stock.
- Identificación de productos con stock bajo.
- API REST protegida mediante JWT.
- Control de acceso mediante roles y permisos.
- Sugerencias de categorías y descripciones mediante inteligencia artificial.

## Roles de usuario

**Administrador**
- Acceso completo a la gestión de productos.
- Consulta del dashboard.
- Actualización de inventario.
- Generación de sugerencias mediante IA.

**Operador**
- Consulta de productos.
- Actualización de cantidades de stock.
- Visualización de productos con stock bajo.
- Sin permisos para crear, editar o eliminar productos.

## Instalación y configuración

### 1. Clonar el repositorio

```bash
git clone https://github.com/Steffanoganahl/StockLite.git
cd StockLite
```

### 2. Crear y activar entorno virtual

En macOS o Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar dependencias

```bash
python -m pip install -r requirements.txt
```

### 4. Configurar variables de entorno

Crear un archivo `.env` a partir de `.env.example` y completar las credenciales correspondientes:

```bash
cp .env.example .env
```

Configurar la clave secreta de Django, las credenciales de PostgreSQL y la clave de Google Gemini.

### 5. Crear la base de datos

Crear previamente una base de datos PostgreSQL llamada `stocklite_db` y configurar el usuario y contraseña en `.env`.

### 6. Ejecutar migraciones

```bash
python manage.py migrate
```

### 7. Crear usuario administrador

```bash
python manage.py createsuperuser
```

### 8. Iniciar el servidor

```bash
python manage.py runserver
```

Aplicación disponible en:

`http://127.0.0.1:8000/`

Panel administrativo:

`http://127.0.0.1:8000/admin/`

## API REST

La API utiliza autenticación JWT.

| Método | Endpoint | Función |
|---|---|---|
| POST | `/api/auth/token/` | Obtener tokens JWT |
| POST | `/api/auth/token/refresh/` | Renovar token |
| GET | `/api/products/` | Listar productos |
| POST | `/api/products/` | Crear producto |
| GET | `/api/products/{id}/` | Consultar producto |
| PUT/PATCH | `/api/products/{id}/` | Actualizar producto |
| DELETE | `/api/products/{id}/` | Eliminar producto |
| PATCH | `/api/products/{id}/stock/` | Actualizar stock |
| POST | `/products/ai-suggest/` | Generar sugerencias de categoría y descripción mediante IA |

Los permisos de cada operación dependen del rol y de los permisos asignados al usuario. El endpoint de sugerencias de IA utiliza autenticación mediante sesión y requiere permisos de administrador, a diferencia de los endpoints REST protegidos mediante JWT.

## Integración de inteligencia artificial

StockLite utiliza Google Gemini para sugerir categorías y descripciones de productos a partir de su nombre.

Las sugerencias son revisadas por el usuario antes de guardar el producto. La inteligencia artificial no modifica directamente la base de datos.

La integración contempla validación de respuestas y manejo controlado de errores cuando el servicio externo no está disponible.

## Pruebas

El proyecto incorpora pruebas automatizadas mediante Django TestCase para verificar:

- Acceso y permisos de usuarios.
- Validación de datos.
- Funcionamiento de la integración con Gemini.
- Manejo de errores y respuestas inválidas.

Ejecutar las pruebas con:

```bash
python manage.py test
```

## Seguridad

- Credenciales y claves API almacenadas mediante variables de entorno.
- Archivo `.env` excluido del control de versiones.
- Autenticación mediante sesiones y JWT.
- Autorización basada en roles y permisos.
- Validación de datos de entrada.
- Uso del ORM de Django para las operaciones con la base de datos.

## Autores

Carmen Araya - Sergio Chavarri - Steffano Ganahl

Proyecto académico – Universidad Mayor

Diciembre de 2026