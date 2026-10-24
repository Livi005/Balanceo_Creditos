"""Script de ejecución para Windows (sin make)."""
import subprocess
import sys

def run(cmd):
    print(f"\n▶️  Ejecutando: {cmd}")
    result = subprocess.run(cmd, shell=True)
    if result.returncode != 0:
        print(f"❌ Error en: {cmd}")
        sys.exit(1)

if __name__ == "__main__":
    run(f"{sys.executable} -m src.optimize")
    run(f"{sys.executable} -m src.analyze")
    run(f"{sys.executable} -m src.visualize")
    print("\n✅ Pipeline completa ejecutada")