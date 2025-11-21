"""
Script de utilidad para ejecutar pruebas del Sistema de Control de Asistencia
Simplifica la ejecución y reporte de pruebas
"""

import os
import sys
import subprocess
import json
from datetime import datetime
from pathlib import Path


class TestRunner:
    """Ejecuta las pruebas y genera reportes"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.manage_py = self.project_root / 'manage.py'
        self.python_exe = sys.executable
        self.test_results = {}
        
    def run_test(self, test_module, verbose=1):
        """Ejecuta un módulo de pruebas"""
        print(f"\n{'='*60}")
        print(f"Ejecutando: {test_module}")
        print(f"{'='*60}\n")
        
        cmd = [
            self.python_exe,
            str(self.manage_py),
            'test',
            f'detector.{test_module}',
            f'-v {verbose}'
        ]
        
        try:
            result = subprocess.run(
                ' '.join(cmd),
                shell=True,
                capture_output=False,
                text=True
            )
            
            self.test_results[test_module] = {
                'status': 'PASS' if result.returncode == 0 else 'FAIL',
                'timestamp': datetime.now().isoformat()
            }
            
            return result.returncode == 0
            
        except Exception as e:
            print(f"Error ejecutando pruebas: {e}")
            self.test_results[test_module] = {
                'status': 'ERROR',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
            return False
    
    def run_all_tests(self, verbose=1):
        """Ejecuta todas las pruebas"""
        print("\n" + "="*60)
        print("SISTEMA DE CONTROL DE ASISTENCIA - SUITE DE PRUEBAS")
        print("="*60)
        
        modules = [
            'test_unit',
            'test_integration',
            'test_functional'
        ]
        
        results = {}
        for module in modules:
            success = self.run_test(module, verbose)
            results[module] = 'PASS' if success else 'FAIL'
        
        self.print_summary(results)
        return all(v == 'PASS' for v in results.values())
    
    def run_coverage(self):
        """Ejecuta pruebas con coverage"""
        print("\n" + "="*60)
        print("Ejecutando pruebas con COVERAGE")
        print("="*60 + "\n")
        
        cmd = [
            'coverage run',
            f'--source=detector',
            f'{self.manage_py} test detector',
            '&& coverage report'
        ]
        
        try:
            subprocess.run(' '.join(cmd), shell=True)
        except Exception as e:
            print(f"Error: Asegúrate de instalar coverage: pip install coverage")
    
    def print_summary(self, results):
        """Imprime resumen de resultados"""
        print("\n" + "="*60)
        print("RESUMEN DE RESULTADOS")
        print("="*60 + "\n")
        
        total = len(results)
        passed = sum(1 for v in results.values() if v == 'PASS')
        failed = total - passed
        
        for module, status in results.items():
            emoji = "✅" if status == "PASS" else "❌"
            print(f"{emoji} {module:30} {status}")
        
        print("\n" + "-"*60)
        print(f"Total:   {total}")
        print(f"Pasadas: {passed} ✅")
        print(f"Fallidas: {failed} ❌")
        print(f"Tasa de éxito: {(passed/total*100):.1f}%")
        print("="*60 + "\n")
        
        if failed == 0:
            print("🎉 ¡TODAS LAS PRUEBAS PASARON! 🎉\n")
        else:
            print(f"⚠️  {failed} pruebas fallaron\n")


def main():
    """Función principal"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Ejecutor de pruebas para Sistema de Control de Asistencia'
    )
    parser.add_argument(
        '--test',
        choices=['all', 'unit', 'integration', 'functional', 'coverage'],
        default='all',
        help='Tipo de pruebas a ejecutar'
    )
    parser.add_argument(
        '-v', '--verbose',
        type=int,
        choices=[0, 1, 2, 3],
        default=1,
        help='Nivel de verbosidad'
    )
    
    args = parser.parse_args()
    
    runner = TestRunner()
    
    if args.test == 'all':
        success = runner.run_all_tests(args.verbose)
    elif args.test == 'unit':
        success = runner.run_test('test_unit', args.verbose)
    elif args.test == 'integration':
        success = runner.run_test('test_integration', args.verbose)
    elif args.test == 'functional':
        success = runner.run_test('test_functional', args.verbose)
    elif args.test == 'coverage':
        runner.run_coverage()
        success = True
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
