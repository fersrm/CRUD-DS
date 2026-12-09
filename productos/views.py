from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView,
)

from .models import Producto


class ProductosDelUsuarioMixin(LoginRequiredMixin):
    def get_queryset(self):
        return super().get_queryset().filter(owner=self.request.user)


class ProductoListView(ProductosDelUsuarioMixin, ListView):
    model = Producto
    template_name = "productos/producto_list.html"
    context_object_name = "productos"


class ProductoDetailView(ProductosDelUsuarioMixin, DetailView):
    model = Producto
    template_name = "productos/producto_detail.html"
    context_object_name = "producto"


class ProductoCreateView(LoginRequiredMixin, CreateView):
    model = Producto

    fields = [
        "nombre",
        "descripcion",
        "precio",
        "stock",
    ]

    template_name = "productos/producto_form.html"

    success_url = reverse_lazy("producto-list")


    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class ProductoUpdateView(ProductosDelUsuarioMixin, UpdateView):
    model = Producto

    fields = [
        "nombre",
        "descripcion",
        "precio",
        "stock",
    ]

    template_name = "productos/producto_form.html"

    success_url = reverse_lazy("producto-list")


class ProductoDeleteView(ProductosDelUsuarioMixin, DeleteView):
    model = Producto

    template_name = "productos/producto_confirm_delete.html"

    success_url = reverse_lazy("producto-list")
