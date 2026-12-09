from rest_framework import serializers

from .models import Producto


class ProductoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Producto
        # El modelo aporta la validación de precio y stock.
        fields = ["id", "nombre", "descripcion", "precio", "stock", "owner"]
        read_only_fields = ["id", "owner"]
