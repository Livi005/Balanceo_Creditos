@echo off
cd /d "%~dp0"
py -3 -m venv .venv || exit /b 1
call .venv\Scripts\activate.bat
python -m pip install "pyinstaller>=6,<7" || exit /b 1
python -m unittest discover -s tests -v || exit /b 1
python -m PyInstaller --noconfirm --clean --onefile --windowed --name Livi_Balanceo_Creditos --add-data "data/mejor_distribucion.csv:data" lanzar.py || exit /b 1
echo Ejecutable: dist\Livi_Balanceo_Creditos.exe
pause
