from django.contrib import admin
from .models import Persona, RegistroAsistencia, EstadisticaDiaria


@admin.register(Persona)
class PersonaAdmin(admin.ModelAdmin):
    list_display = ('dni', 'nombre', 'apellido', 'email', 'activo', 'fecha_registro')
    list_filter = ('activo', 'fecha_registro')
    search_fields = ('nombre', 'apellido', 'dni', 'email')
    ordering = ('apellido', 'nombre')


@admin.register(RegistroAsistencia)
class RegistroAsistenciaAdmin(admin.ModelAdmin):
    list_display = ('persona', 'fecha_hora', 'tipo', 'confianza_deteccion')
    list_filter = ('tipo', 'fecha_hora')
    search_fields = ('persona__nombre', 'persona__apellido', 'persona__dni')
    date_hierarchy = 'fecha_hora'
    ordering = ('-fecha_hora',)


@admin.register(EstadisticaDiaria)
class EstadisticaDiariaAdmin(admin.ModelAdmin):
    list_display = ('fecha', 'total_personas_detectadas', 'total_registros', 'hora_actualizacion')
    list_filter = ('fecha',)
    ordering = ('-fecha',)
