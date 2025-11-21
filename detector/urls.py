from django.urls import path
from . import views

app_name = 'detector'

urlpatterns = [
    # Página principal
    path('', views.index, name='index'),
    
    # Streaming de video
    path('video_feed/', views.video_feed, name='video_feed'),
    
    # API para datos en tiempo real
    path('api/estadisticas/', views.estadisticas_api, name='estadisticas_api'),
    path('api/registros/', views.registros_api, name='registros_api'),
    
    # Gestión de personas
    path('personas/', views.lista_personas, name='lista_personas'),
    path('personas/agregar/', views.agregar_persona, name='agregar_persona'),
    
    # Reportes
    path('reportes/', views.reportes, name='reportes'),
]
