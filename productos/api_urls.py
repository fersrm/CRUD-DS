from django.urls import include, path
from rest_framework.routers import SimpleRouter

from .api import ProductoViewSet, cerrar_sesion, iniciar_sesion, sesion_actual


router = SimpleRouter()
router.register("productos", ProductoViewSet, basename="api-producto")

urlpatterns = [
    path("sesion/", sesion_actual, name="api-sesion"),
    path("sesion/login/", iniciar_sesion, name="api-login"),
    path("sesion/logout/", cerrar_sesion, name="api-logout"),
    path("", include(router.urls)),
]
