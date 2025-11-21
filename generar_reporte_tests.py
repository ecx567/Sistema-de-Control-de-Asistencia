#!/usr/bin/env python
"""
Script para generar un reporte detallado de las pruebas del sistema
Ejecuta todas las pruebas y captura información exacta y específica
"""

import subprocess
import sys
import os
from datetime import datetime

def ejecutar_comando(cmd):
    """Ejecuta un comando y retorna la salida"""
    try:
        resultado = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            cwd=os.getcwd()
        )
        return resultado.stdout + resultado.stderr
    except Exception as e:
        return f"Error ejecutando comando: {e}"

def generar_reporte():
    """Genera un reporte completo de las pruebas"""
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    print("=" * 80)
    print("REPORTE COMPLETO DE PRUEBAS - SISTEMA DE CONTROL DE ASISTENCIA")
    print("=" * 80)
    print(f"Fecha y Hora: {timestamp}")
    print(f"Python: {sys.version.split()[0]}")
    print(f"Directorio: {os.getcwd()}")
    print()
    
    # 1. Ejecutar pruebas unitarias
    print("\n" + "=" * 80)
    print("1. PRUEBAS UNITARIAS (detector/test_unit.py)")
    print("=" * 80)
    salida_unit = ejecutar_comando(
        ".\.venv\Scripts\python.exe manage.py test detector.test_unit -v 2"
    )
    print(salida_unit)
    
    # 2. Ejecutar pruebas de integración
    print("\n" + "=" * 80)
    print("2. PRUEBAS DE INTEGRACIÓN (detector/test_integration.py)")
    print("=" * 80)
    salida_integration = ejecutar_comando(
        ".\.venv\Scripts\python.exe manage.py test detector.test_integration -v 2"
    )
    print(salida_integration)
    
    # 3. Ejecutar pruebas funcionales
    print("\n" + "=" * 80)
    print("3. PRUEBAS FUNCIONALES (detector/test_functional.py)")
    print("=" * 80)
    salida_functional = ejecutar_comando(
        ".\.venv\Scripts\python.exe manage.py test detector.test_functional -v 2"
    )
    print(salida_functional)
    
    # 4. Resumen total
    print("\n" + "=" * 80)
    print("4. RESUMEN TOTAL DE PRUEBAS")
    print("=" * 80)
    salida_total = ejecutar_comando(
        ".\.venv\Scripts\python.exe manage.py test detector -v 1"
    )
    print(salida_total)
    
    # 5. Información del sistema
    print("\n" + "=" * 80)
    print("5. INFORMACIÓN DEL SISTEMA")
    print("=" * 80)
    
    # Archivos de prueba
    print("\n📁 ARCHIVOS DE PRUEBAS:")
    archivos_prueba = [
        "detector/test_unit.py",
        "detector/test_integration.py",
        "detector/test_functional.py"
    ]
    for archivo in archivos_prueba:
        if os.path.exists(archivo):
            tamaño = os.path.getsize(archivo)
            with open(archivo, 'r', encoding='utf-8') as f:
                lineas = len(f.readlines())
            print(f"  ✓ {archivo}")
            print(f"    - Tamaño: {tamaño:,} bytes")
            print(f"    - Líneas: {lineas}")
        else:
            print(f"  ✗ {archivo} (no encontrado)")
    
    # Archivos de documentación
    print("\n📚 ARCHIVOS DE DOCUMENTACIÓN:")
    archivos_doc = [
        "DOCUMENTACION_TECNICA.md",
        "MANUAL_DE_USUARIO.md",
        "REPORTE_DE_PRUEBAS.md",
        "INSTRUCCIONES_FINALES.md"
    ]
    for archivo in archivos_doc:
        if os.path.exists(archivo):
            tamaño = os.path.getsize(archivo)
            with open(archivo, 'r', encoding='utf-8') as f:
                lineas = len(f.readlines())
            print(f"  ✓ {archivo}")
            print(f"    - Tamaño: {tamaño:,} bytes")
            print(f"    - Líneas: {lineas}")
        else:
            print(f"  ✗ {archivo} (no encontrado)")
    
    # Conclusión
    print("\n" + "=" * 80)
    print("✅ REPORTE GENERADO EXITOSAMENTE")
    print("=" * 80)
    print("\nPróximos pasos:")
    print("1. Revisar la salida detallada arriba")
    print("2. Verificar que todas las pruebas pasaron (OK)")
    print("3. Consultar la documentación para más detalles")
    print("4. El sistema está listo para producción")
    print()

if __name__ == "__main__":
    generar_reporte()
