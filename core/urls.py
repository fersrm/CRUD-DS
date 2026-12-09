from .health import healthz
from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import include, path


urlpatterns = [
    path("healthz/", healthz, name="healthz"),
    path(
        "admin/",
        admin.site.urls,
    ),

    path(
        "login/",
        LoginView.as_view(),
        name="login",
    ),

    path(
        "logout/",
        LogoutView.as_view(),
        name="logout",
    ),

    path("api/", include("productos.api_urls")),

    path(
        "",
        include("productos.urls"),
    ),
]
