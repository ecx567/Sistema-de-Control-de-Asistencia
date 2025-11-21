from django.db import models
from django.utils import timezone


class Persona(models.Model):
    """Modelo para registrar personas en el sistema"""
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    dni = models.CharField(max_length=8, unique=True)
    email = models.EmailField(blank=True, null=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Persona'
        verbose_name_plural = 'Personas'
        ordering = ['apellido', 'nombre']

    def __str__(self):
        return f"{self.apellido}, {self.nombre}"


class RegistroAsistencia(models.Model):
    """Modelo para registrar la asistencia mediante detección de rostros"""
    persona = models.ForeignKey(Persona, on_delete=models.CASCADE, related_name='asistencias')
    fecha_hora = models.DateTimeField(default=timezone.now)
    tipo = models.CharField(
        max_length=20,
        choices=[
            ('entrada', 'Entrada'),
            ('salida', 'Salida'),
        ],
        default='entrada'
    )
    confianza_deteccion = models.FloatField(default=0.0, help_text='Nivel de confianza de la detección (0-100)')
    
    class Meta:
        verbose_name = 'Registro de Asistencia'
        verbose_name_plural = 'Registros de Asistencia'
        ordering = ['-fecha_hora']

    def __str__(self):
        return f"{self.persona} - {self.fecha_hora.strftime('%Y-%m-%d %H:%M')} - {self.tipo}"


class EstadisticaDiaria(models.Model):
    """Modelo para almacenar estadísticas diarias"""
    fecha = models.DateField(unique=True)
    total_personas_detectadas = models.IntegerField(default=0)
    total_registros = models.IntegerField(default=0)
    hora_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Estadística Diaria'
        verbose_name_plural = 'Estadísticas Diarias'
        ordering = ['-fecha']

    def __str__(self):
        return f"Estadísticas {self.fecha}"
