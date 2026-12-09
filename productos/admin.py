from django.contrib import admin

from .models import Producto


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "nombre",
        "owner",
        "precio",
        "stock",
        "creado",
    )

    search_fields = (
        "nombre",
        "descripcion",
    )

    list_filter = (
        "creado",
    )

    def save_model(self, request, obj, form, change):
        if not change and obj.owner_id is None:
            obj.owner = request.user
        super().save_model(request, obj, form, change)
