from django.urls import path
from django.contrib.auth.views import LoginView
from . import views

urlpatterns = [
    # Página principal ahora es el registro/inicio de sesión
    path('', views.registro_usuario, name='registro'),
    
    # Mantener la ruta de inicio para compatibilidad
    path('inicio/', views.inicio, name='inicio'),
    
    # Ruta para el login (aunque ya está incluido en la página principal)
    path('login/', views.login_usuario, name='login'),
    
    # Ruta para cerrar sesión
    path('logout/', views.logout_usuario, name='logout'),
    
    # Ruta para enviar mensajes del formulario de contacto
    path('enviar-mensaje/', views.enviar_mensaje, name='enviar_mensaje'),
]
