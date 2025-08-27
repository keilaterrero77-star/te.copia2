from django.db import models
from django.utils import timezone

class MensajeContacto(models.Model):
    TIPO_MENSAJE = [
        ('sugerencia', 'Sugerencia'),
        ('queja', 'Queja'),
        ('comentario', 'Comentario'),
        ('reservacion', 'Reservación'),
    ]
    
    # Dirección del mensaje: 'usuario_admin' o 'admin_usuario'
    DIRECCION_CHOICES = [
        ('usuario_admin', 'Usuario → Administrador'),
        ('admin_usuario', 'Administrador → Usuario'),
    ]
    
    nombre = models.CharField('Nombre', max_length=100)
    email = models.EmailField('Correo Electrónico')
    tipo = models.CharField('Tipo de Mensaje', max_length=20, choices=TIPO_MENSAJE)
    mensaje = models.TextField('Mensaje')
    fecha_envio = models.DateTimeField('Fecha de Envío', default=timezone.now)
    leido = models.BooleanField('¿Leído?', default=False)
    direccion = models.CharField('Dirección', max_length=15, choices=DIRECCION_CHOICES, default='usuario_admin')
    
    class Meta:
        verbose_name = 'Mensaje de Contacto'
        verbose_name_plural = 'Mensajes de Contacto'
        ordering = ['-fecha_envio']
    
    def __str__(self):
        return f"{self.get_tipo_display()} de {self.nombre} ({self.fecha_envio.strftime('%d/%m/%Y')})"

class Platillo(models.Model):
    CATEGORIAS = [
        ('pescados_mariscos', 'Pescados y Mariscos'),
        ('bebidas_cocteles', 'Bebidas y Cócteles'),
        ('especialidades', 'Especialidades de la Casa'),
        ('otros', 'Otros'),
    ]
    nombre = models.CharField(max_length=100)
    categoria = models.CharField(max_length=30, choices=CATEGORIAS)
    descripcion = models.TextField(blank=True)
    imagen = models.ImageField(upload_to='platillos/')

    def __str__(self):
        return self.nombre
