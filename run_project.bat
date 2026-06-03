@echo off
echo =======================================================
echo INICIANDO SISTEMA GLOBAL DE MANTENIMIENTO PREDICTIVO
echo =======================================================

echo.
echo [PASO 1] Ejecutando Pipeline de Datos y Entrenamiento de IA...
python src/analytics/train_model.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERR: El pipeline de datos o el entrenamiento ha fallado. Proceso abortado.
    pause
    exit /b %ERRORLEVEL%
)

echo.
echo [PASO 2] Lanzando Servidor API Flask de Prediccion...
echo (Deje esta ventana abierta para mantener la IA activa)
echo.
python src/analytics/app_flask.py

pause