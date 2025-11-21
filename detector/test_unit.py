"""
Pruebas Unitarias - Sistema de Control de Asistencia con OpenCV
Valida funciones críticas del sistema
"""

from django.test import TestCase
from django.utils import timezone
from datetime import datetime, timedelta
from decimal import Decimal
from .models import Persona, RegistroAsistencia, EstadisticaDiaria
import cv2
import numpy as np


class PersonaModelTest(TestCase):
    """Pruebas unitarias para el modelo Persona"""
    
    def setUp(self):
        """Configurar datos de prueba"""
        self.persona = Persona.objects.create(
            nombre='Juan',
            apellido='Pérez',
            dni='12345678',
            email='juan@ejemplo.com'
        )
    
    def test_crear_persona(self):
        """Verificar que se crea una persona correctamente"""
        self.assertEqual(self.persona.nombre, 'Juan')
        self.assertEqual(self.persona.apellido, 'Pérez')
        self.assertEqual(self.persona.dni, '12345678')
        self.assertTrue(self.persona.activo)
    
    def test_str_persona(self):
        """Verificar el formato string de una persona"""
        self.assertEqual(str(self.persona), 'Pérez, Juan')
    
    def test_persona_activa_por_defecto(self):
        """Verificar que las personas están activas por defecto"""
        self.assertTrue(self.persona.activo)
    
    def test_persona_dni_unico(self):
        """Verificar que el DNI es único"""
        with self.assertRaises(Exception):
            Persona.objects.create(
                nombre='Maria',
                apellido='García',
                dni='12345678'  # DNI duplicado
            )
    
    def test_persona_fecha_registro(self):
        """Verificar que la fecha de registro se asigna automáticamente"""
        self.assertIsNotNone(self.persona.fecha_registro)
        self.assertLessEqual(
            self.persona.fecha_registro,
            timezone.now()
        )
    
    def test_desactivar_persona(self):
        """Verificar que una persona se puede desactivar"""
        self.persona.activo = False
        self.persona.save()
        
        persona_actualizada = Persona.objects.get(pk=self.persona.pk)
        self.assertFalse(persona_actualizada.activo)


class RegistroAsistenciaModelTest(TestCase):
    """Pruebas unitarias para el modelo RegistroAsistencia"""
    
    def setUp(self):
        """Configurar datos de prueba"""
        self.persona = Persona.objects.create(
            nombre='Carlos',
            apellido='López',
            dni='87654321'
        )
    
    def test_crear_registro_entrada(self):
        """Verificar que se crea un registro de entrada"""
        registro = RegistroAsistencia.objects.create(
            persona=self.persona,
            tipo='entrada',
            confianza_deteccion=95.5
        )
        
        self.assertEqual(registro.persona, self.persona)
        self.assertEqual(registro.tipo, 'entrada')
        self.assertEqual(registro.confianza_deteccion, 95.5)
    
    def test_crear_registro_salida(self):
        """Verificar que se crea un registro de salida"""
        registro = RegistroAsistencia.objects.create(
            persona=self.persona,
            tipo='salida',
            confianza_deteccion=92.3
        )
        
        self.assertEqual(registro.tipo, 'salida')
        self.assertEqual(registro.confianza_deteccion, 92.3)
    
    def test_fecha_hora_por_defecto(self):
        """Verificar que la fecha-hora se asigna automáticamente"""
        registro = RegistroAsistencia.objects.create(
            persona=self.persona,
            tipo='entrada'
        )
        
        self.assertIsNotNone(registro.fecha_hora)
        self.assertLessEqual(
            registro.fecha_hora,
            timezone.now()
        )
    
    def test_str_registro(self):
        """Verificar el formato string de un registro"""
        registro = RegistroAsistencia.objects.create(
            persona=self.persona,
            tipo='entrada'
        )
        
        formato_esperado = f"{self.persona} - {registro.fecha_hora.strftime('%Y-%m-%d %H:%M')} - entrada"
        self.assertEqual(str(registro), formato_esperado)
    
    def test_confianza_deteccion_rango(self):
        """Verificar que la confianza está en rango válido"""
        registro = RegistroAsistencia.objects.create(
            persona=self.persona,
            confianza_deteccion=87.5
        )
        
        self.assertGreaterEqual(registro.confianza_deteccion, 0.0)
        self.assertLessEqual(registro.confianza_deteccion, 100.0)


class EstadisticaDiariaModelTest(TestCase):
    """Pruebas unitarias para el modelo EstadisticaDiaria"""
    
    def setUp(self):
        """Configurar datos de prueba"""
        self.fecha = timezone.now().date()
    
    def test_crear_estadistica(self):
        """Verificar que se crea una estadística diaria"""
        stats = EstadisticaDiaria.objects.create(
            fecha=self.fecha,
            total_personas_detectadas=5,
            total_registros=8
        )
        
        self.assertEqual(stats.total_personas_detectadas, 5)
        self.assertEqual(stats.total_registros, 8)
    
    def test_fecha_unica(self):
        """Verificar que solo hay una estadística por día"""
        EstadisticaDiaria.objects.create(
            fecha=self.fecha,
            total_personas_detectadas=5,
            total_registros=8
        )
        
        with self.assertRaises(Exception):
            EstadisticaDiaria.objects.create(
                fecha=self.fecha,
                total_personas_detectadas=10,
                total_registros=15
            )


class DeteccionFuncionesTest(TestCase):
    """Pruebas unitarias para funciones de detección"""
    
    def test_validar_configuracion_cascade(self):
        """Verificar que los clasificadores Haar Cascade están disponibles"""
        face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        self.assertIsNotNone(face_cascade)
        # Verificar que el clasificador no está vacío
        self.assertFalse(face_cascade.empty())
    
    def test_convertir_escala_grises(self):
        """Verificar conversión a escala de grises"""
        # Crear frame de prueba
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        
        # Convertir a escala de grises
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Verificar dimensiones
        self.assertEqual(len(gray.shape), 2)
        self.assertEqual(gray.shape[0], 480)
        self.assertEqual(gray.shape[1], 640)
    
    def test_crear_frame_valido(self):
        """Verificar que se puede crear un frame válido"""
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        
        self.assertEqual(frame.shape, (480, 640, 3))
        self.assertEqual(frame.dtype, np.uint8)


class CalculoAsistenciaTest(TestCase):
    """Pruebas unitarias para cálculos de asistencia"""
    
    def setUp(self):
        """Configurar datos de prueba"""
        self.persona1 = Persona.objects.create(
            nombre='Alice',
            apellido='Smith',
            dni='11111111'
        )
        self.persona2 = Persona.objects.create(
            nombre='Bob',
            apellido='Jones',
            dni='22222222'
        )
    
    def test_contar_personas_activas(self):
        """Verificar conteo de personas activas"""
        personas_activas = Persona.objects.filter(activo=True).count()
        self.assertEqual(personas_activas, 2)
    
    def test_contar_registros_hoy(self):
        """Verificar conteo de registros del día actual"""
        # Crear varios registros sin filtro de fecha
        for i in range(3):
            RegistroAsistencia.objects.create(
                persona=self.persona1 if i % 2 == 0 else self.persona2,
                tipo='entrada'
            )
        
        registros_hoy = RegistroAsistencia.objects.all().count()
        self.assertEqual(registros_hoy, 3)
    
    def test_personas_unicas_hoy(self):
        """Verificar conteo de personas únicas registradas"""
        # Crear múltiples registros de la misma persona
        for i in range(5):
            RegistroAsistencia.objects.create(
                persona=self.persona1,
                tipo='entrada' if i % 2 == 0 else 'salida'
            )
        
        # Crear registro de otra persona
        RegistroAsistencia.objects.create(
            persona=self.persona2,
            tipo='entrada'
        )
        
        personas_unicas = RegistroAsistencia.objects.all().values('persona').distinct().count()
        self.assertEqual(personas_unicas, 2)
    
    def test_promedio_confianza(self):
        """Verificar cálculo de promedio de confianza"""
        confianzas = [95.5, 92.3, 88.7, 94.2]
        
        for i, confianza in enumerate(confianzas):
            persona = self.persona1 if i % 2 == 0 else self.persona2
            RegistroAsistencia.objects.create(
                persona=persona,
                confianza_deteccion=confianza
            )
        
        registros = RegistroAsistencia.objects.all()
        
        # Verificar que hay registros
        self.assertEqual(registros.count(), 4)
        
        promedio = sum(r.confianza_deteccion for r in registros) / registros.count()
        
        self.assertAlmostEqual(promedio, 92.675, places=2)


class OpenCVDetectionTest(TestCase):
    """Pruebas unitarias adicionales para el módulo de detección con OpenCV"""

    def test_deteccion_rostro_imagen_negra(self):
        """Validar que no se detectan rostros en una imagen completamente negra"""
        modelo = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        imagen_negra = np.zeros((500, 500, 3), dtype=np.uint8)
        rostros = modelo.detectMultiScale(imagen_negra, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
        self.assertEqual(len(rostros), 0, "No deberían detectarse rostros en una imagen negra")

    def test_deteccion_rostro_imagen_prueba(self):
        """Validar detección de rostros en una imagen de prueba válida"""
        imagen = cv2.imread('static/images/lena.jpg')  # Ruta local a la imagen
        if imagen is None:
            self.skipTest("Imagen de prueba 'static/images/lena.jpg' no encontrada; saltando test de detección con imagen real")
        modelo = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        rostros = modelo.detectMultiScale(imagen, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
        self.assertGreater(len(rostros), 0, "No se detectaron rostros en la imagen de prueba")
