from django.contrib import admin
from django.contrib import messages
from django.shortcuts import render, redirect
from django.urls import path
from django.utils.html import format_html
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils import timezone

from .models import Platillo, MensajeContacto
from .forms import RespuestaForm

@admin.register(Platillo)
class PlatilloAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'categoria', 'descripcion_corta')
    list_filter = ('categoria',)
    search_fields = ('nombre', 'descripcion')
    
    def descripcion_corta(self, obj):
        return f"{obj.descripcion[:50]}..." if obj.descripcion else ""
    descripcion_corta.short_description = 'Descripción'

@admin.register(MensajeContacto)
class MensajeContactoAdmin(admin.ModelAdmin):
    list_display = ('nombre_email', 'tipo', 'fecha_envio', 'direccion_icono', 'leido_icono', 'acciones')
    list_filter = ('tipo', 'leido', 'fecha_envio', 'direccion')
    search_fields = ('nombre', 'email', 'mensaje')
    date_hierarchy = 'fecha_envio'
    list_per_page = 20
    
    # Mostrar diferentes campos según la dirección del mensaje
    fieldsets = (
        ('Información del Contacto', {
            'fields': ('nombre', 'email', 'tipo')
        }),
        ('Mensaje', {
            'fields': ('mensaje',)
        }),
        ('Estado y Dirección', {
            'fields': ('leido', 'direccion')
        }),
    )
    
    readonly_fields = ('fecha_envio',)
    
    def get_queryset(self, request):
        # Ordenar por fecha de envío descendente por defecto
        return super().get_queryset(request).order_by('-fecha_envio')
    
    def nombre_email(self, obj):
        return format_html(
            '<strong>{}</strong><br><small>{}</small>',
            obj.nombre,
            obj.email
        )
    nombre_email.short_description = 'Contacto'
    nombre_email.admin_order_field = 'nombre'
    
    def direccion_icono(self, obj):
        if obj.direccion == 'usuario_admin':
            return format_html(
                '<span style="color: #4caf50;" title="Mensaje de Usuario">👤→👨‍💼</span>',
            )
        else:
            return format_html(
                '<span style="color: #2196f3;" title="Respuesta de Administrador">👨‍💼→👤</span>',
            )
    direccion_icono.short_description = 'Dirección'
    direccion_icono.admin_order_field = 'direccion'
    
    def tipo_display(self, obj):
        tipos_colores = {
            'sugerencia': 'blue',
            'queja': 'red',
            'comentario': 'green',
            'reservacion': 'purple',
        }
        color = tipos_colores.get(obj.tipo, 'gray')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.get_tipo_display()
        )
    tipo_display.short_description = 'Tipo'
    
    def nombre_email(self, obj):
        return format_html('{}<br><small>{}</small>', obj.nombre, obj.email)
    nombre_email.short_description = 'Contacto'
    nombre_email.admin_order_field = 'nombre'
    
    def leido_icono(self, obj):
        return format_html(
            '✅' if obj.leido else '❌',
        )
    leido_icono.short_description = '¿Leído?'
    leido_icono.admin_order_field = 'leido'
    
    def acciones(self, obj):
        return format_html(
            '<a class="button" href="{}/change/">Ver</a>',
            obj.id
        )
    acciones.short_description = 'Acciones'
    
    def get_queryset(self, request):
        return super().get_queryset(request).order_by('-fecha_envio')
    
    def mark_as_read(self, request, queryset):
        updated = queryset.update(leido=True)
        self.message_user(request, f"{updated} mensaje(s) marcado(s) como leído(s).")
    mark_as_read.short_description = "Marcar como leído"
    
    # Agregar la acción de responder al menú de acciones
    actions = [mark_as_read, 'responder_mensaje']
    
    # Sobrescribir get_urls para agregar nuestra vista personalizada
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                '<int:mensaje_id>/responder/',
                self.admin_site.admin_view(self.responder_mensaje_view),
                name='responder_mensaje',
            ),
        ]
        return custom_urls + urls
    
    # Vista para responder mensajes
    def responder_mensaje_view(self, request, mensaje_id):
        mensaje = MensajeContacto.objects.get(id=mensaje_id)
        
        if request.method == 'POST':
            form = RespuestaForm(request.POST)
            if form.is_valid():
                # Construir el mensaje de respuesta
                asunto = form.cleaned_data['asunto']
                respuesta = form.cleaned_data['mensaje']
                incluir_original = form.cleaned_data['incluir_original']
                
                # Construir el cuerpo del correo
                context = {
                    'nombre': mensaje.nombre,
                    'fecha_original': mensaje.fecha_envio,
                    'tipo_mensaje': mensaje.get_tipo_display(),
                    'mensaje_original': mensaje.mensaje if incluir_original else None,
                    'respuesta': respuesta,
                    'fecha_respuesta': timezone.now(),
                    'soporte_email': settings.DEFAULT_FROM_EMAIL,
                    'solo_texto': False,
                }
                
                # Renderizar la plantilla de correo
                mensaje_html = render_to_string('emails/respuesta_contacto.html', context)
                mensaje_texto = render_to_string('emails/respuesta_contacto.txt', context)
                
                try:
                    # Enviar el correo
                    send_mail(
                        subject=f"Re: {mensaje.get_tipo_display()} - {asunto}",
                        message=mensaje_texto,
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=[mensaje.email],
                        html_message=mensaje_html,
                        fail_silently=False,
                    )
                    
                    # Marcar como leído
                    mensaje.leido = True
                    mensaje.save()
                    
                    # Crear un registro de la respuesta del administrador
                    respuesta = MensajeContacto(
                        nombre="Equipo de Soporte",
                        email=settings.DEFAULT_FROM_EMAIL,
                        tipo=mensaje.tipo,
                        mensaje=respuesta,
                        direccion='admin_usuario',  # Marcar como mensaje de admin a usuario
                        leido=False
                    )
                    respuesta.save()
                    
                    self.message_user(
                        request, 
                        f"Respuesta enviada correctamente a {mensaje.email} y guardada en el sistema.",
                        messages.SUCCESS
                    )
                    
                    return redirect('admin:usuarios_mensajecontacto_changelist')
                    
                except Exception as e:
                    self.message_user(
                        request, 
                        f"Error al enviar el correo: {str(e)}",
                        messages.ERROR
                    )
        else:
            form = RespuestaForm(initial={
                'asunto': f"Sobre su {mensaje.get_tipo_display().lower()}",
                'mensaje': f"Estimado/a {mensaje.nombre},\n\n"
            })
        
        context = {
            'title': f'Responder a {mensaje.nombre}',
            'form': form,
            'mensaje': mensaje,
            'opts': self.model._meta,
            'has_view_permission': self.has_view_permission(request),
            'media': self.media,
        }
        
        return render(
            request,
            'admin/usuarios/mensajecontacto/responder.html',
            context,
        )
    
    # Acción para responder mensajes
    def responder_mensaje(self, request, queryset):
        if queryset.count() != 1:
            self.message_user(
                request, 
                "Por favor seleccione exactamente un mensaje para responder.",
                messages.WARNING
            )
            return
            
        mensaje = queryset.first()
        return redirect('admin:responder_mensaje', mensaje_id=mensaje.id)
    
    responder_mensaje.short_description = "Responder al mensaje seleccionado"
    
    # Sobrescribir change_view para agregar el botón de responder
    def change_view(self, request, object_id, form_url='', extra_context=None):
        extra_context = extra_context or {}
        extra_context['show_responder_button'] = True
        return super().change_view(
            request, object_id, form_url, extra_context=extra_context,
        )
    
    # Sobrescribir response_change para manejar la respuesta después de guardar
    def response_change(self, request, obj):
        if "_responder" in request.POST:
            return redirect('admin:responder_mensaje', mensaje_id=obj.id)
        return super().response_change(request, obj)
        
    # Sobrescribir save_model para enviar correo cuando se crea un mensaje
    def save_model(self, request, obj, form, change):
        # Si es un mensaje nuevo (no una actualización)
        if not change and obj.email:
            try:
                # Construir el contexto para el correo
                context = {
                    'nombre': obj.nombre,
                    'tipo_mensaje': obj.get_tipo_display(),
                    'fecha': obj.fecha_envio,
                    'mensaje': obj.mensaje,
                    'soporte_email': settings.DEFAULT_FROM_EMAIL,
                }
                
                # Renderizar las plantillas de correo
                mensaje_html = render_to_string('emails/confirmacion_contacto.html', context)
                mensaje_texto = render_to_string('emails/confirmacion_contacto.txt', context)
                
                # Enviar el correo de confirmación
                send_mail(
                    subject=f"Confirmación de {obj.get_tipo_display()} - Restaurante Punta Cana",
                    message=mensaje_texto,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[obj.email],
                    html_message=mensaje_html,
                    fail_silently=False,
                )
                
                # Guardar el mensaje
                super().save_model(request, obj, form, change)
                
                # Mostrar mensaje de éxito
                self.message_user(
                    request,
                    f"Mensaje guardado y correo de confirmación enviado a {obj.email}",
                    messages.SUCCESS
                )
                
            except Exception as e:
                # Si hay un error al enviar el correo, guardar igualmente el mensaje
                super().save_model(request, obj, form, change)
                
                # Mostrar mensaje de advertencia
                self.message_user(
                    request,
                    f"Mensaje guardado, pero hubo un error al enviar el correo de confirmación: {str(e)}",
                    messages.WARNING
                )
        else:
            # Para actualizaciones, solo guardar sin enviar correo
            super().save_model(request, obj, form, change)
