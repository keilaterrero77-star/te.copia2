from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from .models import Platillo, MensajeContacto

# Vista de inicio dinámica

def inicio(request):
    # Mostrar la página de inicio a todos los usuarios, autenticados o no
    pescados_mariscos = Platillo.objects.filter(categoria='pescados_mariscos')
    bebidas_cocteles = Platillo.objects.filter(categoria='bebidas_cocteles')
    especialidades = Platillo.objects.filter(categoria='especialidades')
    otros = Platillo.objects.filter(categoria='otros')  # Añadido para incluir la categoría 'otros'
    
    # Si el usuario no está autenticado, mostrar un mensaje de bienvenida diferente
    if not request.user.is_authenticated:
        messages.info(request, '¡Bienvenido! Regístrate o inicia sesión para una mejor experiencia.')
    
    return render(request, 'inicio.html', {
        'pescados_mariscos': pescados_mariscos,
        'bebidas_cocteles': bebidas_cocteles,
        'especialidades': especialidades,
        'otros': otros,  # Añadido para incluir la categoría 'otros' en el contexto
        'user_authenticated': request.user.is_authenticated
    })

# Vista de registro de usuario

def registro_usuario(request):
    # Si el usuario ya está autenticado, mostrar un mensaje pero permitir ver la página
    if request.user.is_authenticated:
        messages.info(request, f'Ya has iniciado sesión como {request.user.username}')
    
    # Inicializar formularios sin datos iniciales
    registro_form = UserCreationForm(initial=None)
    login_form = AuthenticationForm(request=None)
    
    if request.method == 'POST':
        # Determinar qué formulario se envió
        form_type = request.POST.get('form_type', '')
        
        # Procesar registro
        if form_type == 'register':
            registro_form = UserCreationForm(request.POST)
            if registro_form.is_valid():
                user = registro_form.save()
                login(request, user)
                messages.success(request, '¡Registro exitoso! ¡Bienvenido a Restaurante Playa Paraíso!')
                return redirect('inicio')
            else:
                # Mostrar errores de validación
                for field, errors in registro_form.errors.items():
                    for error in errors:
                        messages.error(request, f"{registro_form.fields[field].label}: {error}")
                
                # Mostrar el formulario de registro y ocultar el de login
                return render(request, 'usuarios/registro.html', {
                    'registro_form': registro_form,
                    'login_form': login_form,
                    'show_login': False
                })
        
        # Procesar inicio de sesión
        elif form_type == 'login':
            login_form = AuthenticationForm(data=request.POST)
            if login_form.is_valid():
                user = login_form.get_user()
                login(request, user)
                messages.success(request, f'¡Bienvenido de nuevo, {user.username}!')
                return redirect('inicio')
            else:
                messages.error(request, 'Usuario o contraseña incorrectos. Por favor, inténtalo de nuevo.')
                # Mostrar el formulario de login y ocultar el de registro
                return render(request, 'usuarios/registro.html', {
                    'registro_form': registro_form,
                    'login_form': login_form,
                    'show_login': True
                })
    
    # Si es una petición GET o hay un error, mostrar el formulario correspondiente
    show_login = request.GET.get('login', 'false').lower() == 'true'
    
    return render(request, 'usuarios/registro.html', {
        'registro_form': registro_form,
        'login_form': login_form,
        'show_login': show_login
    })

# Vista de inicio de sesión

def login_usuario(request):
    # Si el usuario ya está autenticado, redirigir a la página de inicio
    if request.user.is_authenticated:
        return redirect('inicio')
    
    # Inicializar formularios sin datos iniciales
    registro_form = UserCreationForm(initial=None)
    login_form = AuthenticationForm(request=None)
    
    if request.method == 'POST':
        login_form = AuthenticationForm(data=request.POST)
        if login_form.is_valid():
            user = login_form.get_user()
            login(request, user)
            messages.success(request, f'¡Bienvenido de nuevo, {user.username}!')
            return redirect('inicio')
        else:
            messages.error(request, 'Usuario o contraseña incorrectos. Por favor, inténtalo de nuevo.')
    
    # Mostrar el formulario de login en la página de registro
    return render(request, 'usuarios/registro.html', {
        'registro_form': registro_form,
        'login_form': login_form,
        'show_login': True
    })

# Vista para cerrar sesión

def logout_usuario(request):
    logout(request)
    return redirect('inicio')

@require_http_methods(["POST"])
@csrf_exempt  # Solo para desarrollo, en producción usa CSRF correctamente
def enviar_mensaje(request):
    if request.method == 'POST':
        try:
            # Obtener datos del formulario
            nombre = request.POST.get('nombre', '').strip()
            email = request.POST.get('email', '').strip()
            tipo = request.POST.get('tipo', '').strip()
            mensaje = request.POST.get('mensaje', '').strip()
            
            # Validar campos requeridos
            if not all([nombre, email, tipo, mensaje]):
                return JsonResponse({
                    'success': False,
                    'message': 'Todos los campos son obligatorios.'
                }, status=400)
            
            # Validar formato de correo electrónico
            from django.core.validators import validate_email
            from django.core.exceptions import ValidationError
            try:
                validate_email(email)
            except ValidationError:
                return JsonResponse({
                    'success': False,
                    'message': 'Por favor ingresa un correo electrónico válido.'
                }, status=400)
            
            # Crear y guardar el mensaje
            nuevo_mensaje = MensajeContacto(
                nombre=nombre,
                email=email,
                tipo=tipo,
                mensaje=mensaje,
                fecha_envio=timezone.now()
            )
            nuevo_mensaje.save()
            
            # Enviar notificación por correo (opcional)
            try:
                from django.core.mail import send_mail
                from django.conf import settings
                
                asunto = f"Nuevo mensaje de contacto: {nuevo_mensaje.get_tipo_display()}"
                mensaje_correo = f"""
                Has recibido un nuevo mensaje a través del formulario de contacto:
                
                Nombre: {nombre}
                Email: {email}
                Tipo: {nuevo_mensaje.get_tipo_display()}
                Fecha: {nuevo_mensaje.fecha_envio.strftime('%d/%m/%Y %H:%M')}
                
                Mensaje:
                {mensaje}
                
                --
                Este es un mensaje automático, por favor no responder directamente.
                """
                
                send_mail(
                    asunto,
                    mensaje_correo,
                    settings.DEFAULT_FROM_EMAIL,
                    [settings.ADMIN_EMAIL],  # Asegúrate de configurar esto en settings.py
                    fail_silently=True,
                )
            except Exception as e:
                # Si hay un error al enviar el correo, lo registramos pero no fallamos
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"Error al enviar notificación de contacto: {str(e)}")
            
            return JsonResponse({
                'success': True,
                'message': '¡Mensaje enviado con éxito! Nos pondremos en contacto contigo pronto.'
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': 'Ocurrió un error al procesar tu mensaje. Por favor, inténtalo de nuevo más tarde.'
            }, status=500)
    
    return JsonResponse({
        'success': False,
        'message': 'Método no permitido.'
    }, status=405)
