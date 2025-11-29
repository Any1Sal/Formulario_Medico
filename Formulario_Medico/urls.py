from django.contrib import admin
from django.urls import path
from Ingreso_pacientes import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.inicio, name='inicio'),
    path('login/', views.inicio, name='login'),
    path('menu/ambulancia/', views.menu_ambulancia, name='menu_ambulancia'),
    path('menu/hospital/', views.menu_hospital, name='menu_hospital'),
    path('menu/admin/', views.menu_admin, name='menu_admin'),
    path('cerrar_sesion/', views.cerrar_sesion, name='cerrar_sesion'),
    path('formulario/', views.formulario, name='formulario'),
    path('insertar/', views.insertar, name='insertar'),
    path('listado/', views.listado, name='listado'),
    path('listado_reciente/', views.listado_reciente, name='listado_reciente'),
    path('crearUsuario/', views.crearUsuario, name='crearUsuario'),
    path('insertarUsuario/', views.insertarUsuario, name='insertarUsuario'),
    path('listadoUsuario/', views.listadoUsuario, name='listadoUsuario'),
    path('modificarPaciente/<int:id>', views.verModificar_paciente, name='verModificar_paciente'),
    path('actualizar_paciente/<int:id>', views.modificar_paciente, name='modificar_paciente'),
    path('eliminarPaciente/<int:id>', views.eliminar_paciente, name='eliminar_paciente'),
    path('buscar/', views.buscar_pacientes, name="buscar_pacientes"),
    path('buscarUsuarios/', views.buscar_usuarios, name='buscar_usuarios'),
    path('exportarPaciente/<int:id>/', views.exportarPaciente, name='exportar_paciente'),
    path('modificarUsuario/<int:id>', views.verModificar_usuario, name='verModificar_usuario'),
    path('actualizar_usuario/<int:id>', views.modificar_usuario, name='modificar_usuario'),
    path('eliminarUsuario/<int:id>', views.eliminar_usuario, name='eliminar_usuario'),
    path('listadoHistorial/', views.listado_historial, name='listado_historial'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]