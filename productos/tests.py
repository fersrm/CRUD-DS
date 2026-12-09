from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from .models import Producto


ORIGEN_CLIENTE = "http://127.0.0.1:5500"
CLAVE_PRUEBA = "clave-exclusiva-de-pruebas"


@override_settings(
    SECURE_SSL_REDIRECT=False,
    CORS_ALLOWED_ORIGINS=[ORIGEN_CLIENTE],
    CSRF_TRUSTED_ORIGINS=[ORIGEN_CLIENTE],
)
class SeguridadProductosTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.ana = User.objects.create_user("ana", password=CLAVE_PRUEBA)
        cls.luis = User.objects.create_user("luis", password=CLAVE_PRUEBA)
        cls.producto_ana = Producto.objects.create(owner=cls.ana, nombre="De Ana", precio="10.00")
        cls.producto_luis = Producto.objects.create(owner=cls.luis, nombre="De Luis", precio="20.00")
        Producto.objects.create(nombre="Producto anterior", precio="30.00")

    def test_api_requiere_sesion(self):
        self.assertEqual(self.client.get(reverse("api-producto-list")).status_code, 403)

    def test_api_limita_listado_y_acceso_directo_al_propietario(self):
        self.client.force_login(self.ana)
        respuesta = self.client.get(reverse("api-producto-list"))
        self.assertEqual([producto["id"] for producto in respuesta.json()], [self.producto_ana.pk])

        ruta_ajena = reverse("api-producto-detail", args=[self.producto_luis.pk])
        for metodo in ("get", "patch", "put", "delete"):
            with self.subTest(metodo=metodo):
                self.assertEqual(getattr(self.client, metodo)(ruta_ajena).status_code, 404)

    def test_api_asigna_owner_y_lo_protege_de_cambios(self):
        self.client.force_login(self.ana)
        respuesta = self.client.post(reverse("api-producto-list"), {
            "nombre": "Nuevo", "precio": "5.00", "stock": 2, "owner": self.luis.pk,
        }, content_type="application/json")
        self.assertEqual(respuesta.status_code, 201)
        self.assertEqual(respuesta.json()["owner"], self.ana.pk)

        ruta = reverse("api-producto-detail", args=[respuesta.json()["id"]])
        respuesta = self.client.patch(ruta, {
            "nombre": "Editado", "owner": self.luis.pk,
        }, content_type="application/json")
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()["owner"], self.ana.pk)
        self.assertEqual(respuesta.json()["nombre"], "Editado")
        self.assertEqual(self.client.delete(ruta).status_code, 204)

    def test_api_valida_precio_y_stock(self):
        self.client.force_login(self.ana)
        respuesta = self.client.post(reverse("api-producto-list"), {
            "nombre": "Inválido", "precio": "-1.00", "stock": -1,
        }, content_type="application/json")
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("precio", respuesta.json())
        self.assertIn("stock", respuesta.json())

    def test_crud_web_comparte_los_permisos_y_el_propietario(self):
        self.client.force_login(self.ana)
        respuesta = self.client.get(reverse("producto-list"))
        self.assertEqual(list(respuesta.context["productos"]), [self.producto_ana])

        for vista in ("producto-detail", "producto-update", "producto-delete"):
            with self.subTest(vista=vista):
                ruta = reverse(vista, args=[self.producto_luis.pk])
                self.assertEqual(self.client.get(ruta).status_code, 404)

        respuesta = self.client.post(reverse("producto-create"), {
            "nombre": "Desde la web", "precio": "10.00", "stock": 0, "owner": self.luis.pk,
        })
        self.assertRedirects(respuesta, reverse("producto-list"))
        self.assertEqual(Producto.objects.get(nombre="Desde la web").owner, self.ana)

    def test_login_es_protegido_por_csrf_e_invalida_sesion_al_salir(self):
        cliente = Client(enforce_csrf_checks=True, headers={"Origin": ORIGEN_CLIENTE})
        ruta_sesion = reverse("api-sesion")
        ruta_login = reverse("api-login")
        ruta_logout = reverse("api-logout")
        ruta_productos = reverse("api-producto-list")
        credenciales = {"username": "ana", "password": CLAVE_PRUEBA}
        csrf_anonimo = cliente.get(ruta_sesion).json()["csrfToken"]

        self.assertEqual(cliente.post(ruta_login, credenciales).status_code, 403)
        respuesta = cliente.post(ruta_login, credenciales, headers={"X-CSRFToken": csrf_anonimo})
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()["usuario"], "ana")
        self.assertTrue(respuesta.cookies["sessionid"]["httponly"])
        csrf_autenticado = respuesta.json()["csrfToken"]

        self.assertEqual(cliente.get(ruta_productos).status_code, 200)
        datos_producto = {"nombre": "Producto", "precio": "1.00", "stock": 0}
        respuesta = cliente.post(ruta_productos, datos_producto, headers={"X-CSRFToken": csrf_anonimo})
        self.assertEqual(respuesta.status_code, 403)
        respuesta = cliente.post(ruta_productos, datos_producto, headers={"X-CSRFToken": csrf_autenticado})
        self.assertEqual(respuesta.status_code, 201)

        self.assertEqual(cliente.post(ruta_logout).status_code, 403)
        respuesta = cliente.post(ruta_logout, headers={"X-CSRFToken": csrf_autenticado})
        self.assertEqual(respuesta.status_code, 204)
        self.assertEqual(cliente.get(ruta_productos).status_code, 403)

    def test_cors_habilita_solo_el_cliente_configurado_en_api(self):
        ruta = reverse("api-producto-list")
        headers = {
            "Origin": ORIGEN_CLIENTE,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type,x-csrftoken",
        }
        respuesta = self.client.options(ruta, headers=headers)
        self.assertEqual(respuesta["Access-Control-Allow-Origin"], ORIGEN_CLIENTE)
        self.assertEqual(respuesta["Access-Control-Allow-Credentials"], "true")
        self.assertIn("x-csrftoken", respuesta["Access-Control-Allow-Headers"])

        respuesta = self.client.options(ruta, headers={**headers, "Origin": "https://otro.example"})
        self.assertNotIn("Access-Control-Allow-Origin", respuesta)
        respuesta = self.client.get(reverse("login"), headers={"Origin": ORIGEN_CLIENTE})
        self.assertNotIn("Access-Control-Allow-Origin", respuesta)
