@echo off
cd /d "%~dp0comercial"
where npm >nul 2>nul || (echo Para COMPILAR instala Node.js 24. El ejecutable final no requiere Node ni Python. & exit /b 1)
call npm ci || exit /b 1
call npm test || exit /b 1
node build-standalone.cjs || exit /b 1
call npm run pack:win || exit /b 1
echo Ejecutable en comercial\dist
pause
