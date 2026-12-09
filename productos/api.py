from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.http import HttpResponse, JsonResponse
from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_GET, require_POST
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ModelViewSet

from .models import Producto
from .serializers import ProductoSerializer


@method_decorator(never_cache, name="dispatch")
class ProductoViewSet(ModelViewSet):
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = ProductoSerializer

    def get_queryset(self):
        # El mismo filtro protege el listado, el detalle, la edición y el borrado.
        return Producto.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


@never_cache
@require_GET
def sesion_actual(request):
    usuario = request.user.get_username() if request.user.is_authenticated else None
    return JsonResponse({"usuario": usuario, "csrfToken": get_token(request)})


@never_cache
@require_POST
@csrf_protect
def iniciar_sesion(request):
    form = AuthenticationForm(request, data=request.POST)
    if not form.is_valid():
        return JsonResponse({"detail": "Usuario o contraseña incorrectos."}, status=400)

    user = form.get_user()
    login(request, user)
    # Django rota el token CSRF al iniciar sesión.
    return JsonResponse({"usuario": user.get_username(), "csrfToken": get_token(request)})


@never_cache
@require_POST
@csrf_protect
def cerrar_sesion(request):
    logout(request)
    return HttpResponse(status=204)
