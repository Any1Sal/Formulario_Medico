from django.contrib import admin
from Ingreso_pacientes.models import usuario

@admin.register(usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'rut', 'correo', 'tipo')
