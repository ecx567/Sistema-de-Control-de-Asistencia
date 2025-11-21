import cv2
import numpy as np
from datetime import datetime, timedelta
from django.utils import timezone
from .models import RegistroAsistencia, Persona, EstadisticaDiaria


class VideoCamera:
    """Clase para manejar la captura y procesamiento de video con OpenCV"""
    
    def __init__(self):
        self.video = cv2.VideoCapture(0)
        
        # Cargar el clasificador de rostros de OpenCV (Haar Cascade)
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        # Cargar el clasificador de ojos para mejor precisión
        self.eye_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_eye.xml'
        )
        
        # Contador de rostros detectados
        self.faces_detected = 0
        self.last_detection_time = {}
        
        # Configuración de detección
        self.detection_cooldown = 5  # segundos entre registros de la misma persona
        
    def __del__(self):
        """Liberar la cámara al destruir el objeto"""
        self.video.release()
    
    def detect_faces(self, frame):
        """Detectar rostros en el frame usando OpenCV"""
        # Convertir a escala de grises para mejor detección
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detectar rostros
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30),
            flags=cv2.CASCADE_SCALE_IMAGE
        )
        
        return faces, gray
    
    def process_detection(self, face_id, confidence):
        """Procesar la detección y registrar asistencia si es necesario"""
        current_time = timezone.now()
        
        # Verificar si pasó el tiempo de cooldown
        if face_id in self.last_detection_time:
            time_diff = (current_time - self.last_detection_time[face_id]).total_seconds()
            if time_diff < self.detection_cooldown:
                return False
        
        # Registrar detección
        self.last_detection_time[face_id] = current_time
        
        # En un sistema real, aquí se haría reconocimiento facial
        # Por ahora, simulamos registrando como "Persona detectada"
        try:
            # Obtener o crear persona de prueba
            persona, created = Persona.objects.get_or_create(
                dni=f"DETECT{face_id:04d}",
                defaults={
                    'nombre': f'Persona',
                    'apellido': f'#{face_id}',
                    'email': f'persona{face_id}@ejemplo.com'
                }
            )
            
            # Registrar asistencia
            RegistroAsistencia.objects.create(
                persona=persona,
                tipo='entrada',
                confianza_deteccion=confidence
            )
            
            # Actualizar estadísticas
            hoy = current_time.date()
            stats, created = EstadisticaDiaria.objects.get_or_create(
                fecha=hoy,
                defaults={
                    'total_personas_detectadas': 0,
                    'total_registros': 0
                }
            )
            stats.total_registros += 1
            stats.total_personas_detectadas = RegistroAsistencia.objects.filter(
                fecha_hora__date=hoy
            ).values('persona').distinct().count()
            stats.save()
            
            return True
            
        except Exception as e:
            print(f"Error al procesar detección: {e}")
            return False
    
    def draw_face_rectangle(self, frame, face, face_id, confidence):
        """Dibujar rectángulo y información sobre el rostro detectado"""
        x, y, w, h = face
        
        # Color del rectángulo según confianza (verde: alta, amarillo: media, rojo: baja)
        if confidence > 80:
            color = (0, 255, 0)  # Verde
        elif confidence > 60:
            color = (0, 255, 255)  # Amarillo
        else:
            color = (0, 0, 255)  # Rojo
        
        # Dibujar rectángulo alrededor del rostro
        cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
        
        # Agregar etiqueta con información
        label = f'Rostro #{face_id} ({confidence:.1f}%)'
        cv2.putText(
            frame, 
            label, 
            (x, y-10), 
            cv2.FONT_HERSHEY_SIMPLEX, 
            0.5, 
            color, 
            2
        )
        
        # Agregar marca de tiempo
        timestamp = datetime.now().strftime('%H:%M:%S')
        cv2.putText(
            frame,
            timestamp,
            (x, y+h+20),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.4,
            color,
            1
        )
    
    def get_frame(self):
        """Capturar y procesar frame de video"""
        success, frame = self.video.read()
        
        if not success:
            return b''
        
        # Detectar rostros
        faces, gray = self.detect_faces(frame)
        
        # Actualizar contador
        self.faces_detected = len(faces)
        
        # Procesar cada rostro detectado
        for idx, (x, y, w, h) in enumerate(faces):
            # Extraer región del rostro
            roi_gray = gray[y:y+h, x:x+w]
            
            # Detectar ojos para mejorar confianza
            eyes = self.eye_cascade.detectMultiScale(roi_gray)
            
            # Calcular confianza basada en tamaño y detección de ojos
            area = w * h
            confidence = min(100, (area / 100) + (len(eyes) * 15))
            
            # Dibujar información en el frame
            self.draw_face_rectangle(frame, (x, y, w, h), idx + 1, confidence)
            
            # Procesar detección (registrar si es necesario)
            if confidence > 60:  # Solo registrar si la confianza es alta
                self.process_detection(idx + 1, confidence)
        
        # Agregar información general en el frame
        info_text = f'Rostros detectados: {self.faces_detected}'
        cv2.putText(
            frame,
            info_text,
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )
        
        # Agregar fecha y hora
        datetime_text = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        cv2.putText(
            frame,
            datetime_text,
            (10, frame.shape[0] - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (255, 255, 255),
            1
        )
        
        # Codificar frame a JPEG
        ret, jpeg = cv2.imencode('.jpg', frame)
        return jpeg.tobytes()
