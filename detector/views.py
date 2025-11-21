from django.shortcuts import render, redirect
from django.http import StreamingHttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.db.models import Count, Q
from django.db.models.functions import TruncDate
from datetime import datetime, timedelta
import cv2
import numpy as np
from .models import Persona, RegistroAsistencia, EstadisticaDiaria
from .camera import VideoCamera


def index(request):
    """Vista principal con streaming de video en tiempo real"""
    # Obtener estadísticas del día actual
    hoy = timezone.now().date()
    total_personas = Persona.objects.filter(activo=True).count()
    registros_hoy = RegistroAsistencia.objects.filter(
        fecha_hora__date=hoy
    ).count()
    
    # Personas detectadas hoy (únicas)
    personas_hoy = RegistroAsistencia.objects.filter(
        fecha_hora__date=hoy
    ).values('persona').distinct().count()
    
    context = {
        'total_personas': total_personas,
        'registros_hoy': registros_hoy,
        'personas_hoy': personas_hoy,
    }
    return render(request, 'detector/index.html', context)


def gen(camera):
    """Generador para streaming de video"""
    while True:
        frame = camera.get_frame()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n\r\n')


def video_feed(request):
    """Vista para el streaming de video en tiempo real"""
    return StreamingHttpResponse(
        gen(VideoCamera()),
        content_type='multipart/x-mixed-replace; boundary=frame'
    )


def estadisticas_api(request):
    """API para obtener estadísticas en tiempo real"""
    hoy = timezone.now().date()
    
    # Estadísticas del día
    total_personas = Persona.objects.filter(activo=True).count()
    registros_hoy = RegistroAsistencia.objects.filter(
        fecha_hora__date=hoy
    ).count()
    personas_hoy = RegistroAsistencia.objects.filter(
        fecha_hora__date=hoy
    ).values('persona').distinct().count()
    
    # Últimos registros
    ultimos_registros = RegistroAsistencia.objects.select_related('persona').filter(
        fecha_hora__date=hoy
    )[:10]
    
    registros_data = [
        {
            'persona': f"{reg.persona.nombre} {reg.persona.apellido}",
            'hora': reg.fecha_hora.strftime('%H:%M:%S'),
            'tipo': reg.tipo,
            'confianza': round(reg.confianza_deteccion, 2)
        }
        for reg in ultimos_registros
    ]
    
    data = {
        'total_personas': total_personas,
        'registros_hoy': registros_hoy,
        'personas_hoy': personas_hoy,
        'ultimos_registros': registros_data,
        'hora_actual': timezone.now().strftime('%H:%M:%S')
    }
    
    return JsonResponse(data)


def registros_api(request):
    """API para obtener registros de asistencia"""
    fecha_str = request.GET.get('fecha', None)
    
    if fecha_str:
        try:
            fecha = datetime.strptime(fecha_str, '%Y-%m-%d').date()
        except ValueError:
            fecha = timezone.now().date()
    else:
        fecha = timezone.now().date()
    
    registros = RegistroAsistencia.objects.select_related('persona').filter(
        fecha_hora__date=fecha
    ).order_by('-fecha_hora')
    
    data = [
        {
            'id': reg.id,
            'persona': f"{reg.persona.nombre} {reg.persona.apellido}",
            'dni': reg.persona.dni,
            'fecha_hora': reg.fecha_hora.strftime('%Y-%m-%d %H:%M:%S'),
            'tipo': reg.tipo,
            'confianza': round(reg.confianza_deteccion, 2)
        }
        for reg in registros
    ]
    
    return JsonResponse({'registros': data})


def lista_personas(request):
    """Vista para listar personas registradas"""
    personas = Persona.objects.filter(activo=True).order_by('apellido', 'nombre')
    
    context = {
        'personas': personas,
    }
    return render(request, 'detector/personas.html', context)


def agregar_persona(request):
    """Vista para agregar una nueva persona"""
    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        apellido = request.POST.get('apellido')
        dni = request.POST.get('dni')
        email = request.POST.get('email', '')
        
        if nombre and apellido and dni:
            Persona.objects.create(
                nombre=nombre,
                apellido=apellido,
                dni=dni,
                email=email
            )
            return redirect('detector:lista_personas')
    
    return render(request, 'detector/agregar_persona.html')


def reportes(request):
    """Vista para mostrar reportes y estadísticas"""
    # Últimos 7 días
    fecha_inicio = timezone.now().date() - timedelta(days=7)
    
    # Registros por día usando TruncDate para mejor compatibilidad
    registros_por_dia = RegistroAsistencia.objects.filter(
        fecha_hora__date__gte=fecha_inicio
    ).annotate(
        fecha=TruncDate('fecha_hora')
    ).values('fecha').annotate(
        total=Count('id')
    ).order_by('fecha')
    
    # Top 5 personas con más registros
    top_personas = RegistroAsistencia.objects.filter(
        fecha_hora__date__gte=fecha_inicio
    ).values(
        'persona__nombre', 'persona__apellido'
    ).annotate(
        total=Count('id')
    ).order_by('-total')[:5]
    
    # Totales generales
    total_personas = Persona.objects.filter(activo=True).count()
    registros_hoy = RegistroAsistencia.objects.filter(
        fecha_hora__date=timezone.now().date()
    ).count()
    
    context = {
        'registros_por_dia': list(registros_por_dia),
        'top_personas': list(top_personas),
        'fecha_inicio': fecha_inicio,
        'fecha_fin': timezone.now().date(),
        'total_personas': total_personas,
        'registros_hoy': registros_hoy,
    }
    return render(request, 'detector/reportes.html', context)
