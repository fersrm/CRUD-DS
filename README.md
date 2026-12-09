# Seguridad en una API de productos

La API usa las mismas cuentas que el login de Django. Al crear un producto, el servidor asigna `owner` a la cuenta autenticada. Tanto la API como el CRUD web filtran por ese propietario. Los productos que ya existían sin dueño quedan guardados y pueden asignarse desde el administrador de Django.

## Ejecutar el ejemplo en Windows

Con Python 3.12 o posterior, instala las dependencias en un entorno virtual. Si ya tienes uno activo, puedes omitir los dos primeros comandos.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

En el `.env` de la raíz, mantén tu `SECRET_KEY` local y configura los siguientes valores para la práctica por HTTP en tu equipo. Si creas el archivo desde cero, genera una clave con `python -c "import secrets; print(secrets.token_urlsafe(50))"` y guárdala en `SECRET_KEY`.

```dotenv
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
SECURE_SSL_REDIRECT=False
SESSION_COOKIE_SECURE=False
CSRF_COOKIE_SECURE=False
CORS_ALLOWED_ORIGINS=http://127.0.0.1:5500
CSRF_TRUSTED_ORIGINS=http://127.0.0.1:5500
```

```powershell
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

Desde otra terminal, con el entorno virtual activo y en la raíz del proyecto, sirve el HTML estático.

```powershell
python -m http.server 5500 --bind 127.0.0.1 --directory cliente_api
```

Abre `http://127.0.0.1:5500/` en el navegador. Usa `127.0.0.1` para ambas direcciones. Los puertos distintos permiten probar solicitudes entre orígenes y el host compartido permite usar la cookie de sesión en este ejemplo. CORS autoriza al HTML a leer las respuestas de `/api/`. Para iniciar sesión, crear productos y cerrar sesión, Django también comprueba `X-CSRFToken`.

## Demostración con dos cuentas

Puedes crear las cuentas desde `/admin/` si ya tienes un administrador. También puedes usar `python manage.py shell` y ejecutar estas líneas, que piden las contraseñas sin mostrarlas.

```python
from getpass import getpass
from django.contrib.auth import get_user_model

Usuario = get_user_model()
Usuario.objects.create_user(username="ana", password=getpass("Clave de Ana: "))
Usuario.objects.create_user(username="luis", password=getpass("Clave de Luis: "))
```

1. Entra al cliente HTML como `ana` y registra un producto.
2. Cierra sesión. Entra como `luis` y comprueba que el producto de Ana queda fuera del listado. Registra un producto para Luis.
3. Vuelve a entrar como `ana` y comprueba que tu listado contiene solo el producto de Ana.
4. Ejecuta `python manage.py test` para verificar también que el acceso directo a un producto ajeno devuelve `404` y que la API exige una sesión.

## Código para revisar en clase

| Archivo | Qué muestra |
| --- | --- |
| `productos/api.py` | `IsAuthenticated`, filtro por usuario, asignación del propietario en el servidor y login de sesión con CSRF. |
| `productos/serializers.py` y `productos/models.py` | Campos permitidos, `id` y `owner` de solo lectura, precio y stock no negativos. |
| `cliente_api/app.js` | Consumo con `fetch`, cookies de sesión, tiempo de espera, rechazo de redirecciones y validación del estado HTTP y de los datos recibidos. |

La colección está en `/api/productos/` (`GET` y `POST`). Cada producto tiene una ruta `/api/productos/<id>/` (`GET`, `PUT`, `PATCH` y `DELETE`).

### El mismo patrón al consumir un proveedor desde Python

La URL es ilustrativa. Sustitúyela por la del proveedor de la práctica y ajusta la validación a su contrato de datos.

```python
import requests

respuesta = requests.get(
    "https://api.proveedor.example/catalogo",
    timeout=(3, 8),
    allow_redirects=False,
)
respuesta.raise_for_status()
if respuesta.status_code != 200:
    raise ValueError(f"Estado HTTP inesperado: {respuesta.status_code}")

datos = respuesta.json()
if not isinstance(datos, list) or len(datos) > 100:
    raise ValueError("Se esperaba una lista de hasta 100 productos.")
if any(
    not isinstance(item, dict)
    or not isinstance(item.get("nombre"), str)
    or not 1 <= len(item["nombre"]) <= 100
    for item in datos
):
    raise ValueError("El catálogo contiene un producto inválido.")
```
