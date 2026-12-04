@echo off
chcp 65001 >nul
cd /d "%~dp0"
:menu
cls
echo ==========================================
echo   Correcao de Fotos Antigas
echo ==========================================
echo.
echo   Rede local:
echo     [1] ATIVADA     - outros computadores abrem o app
echo     [2] DESATIVADA  - so abre neste computador
echo     [3] So a aba de teste na rede
echo.
set /p op="Escolha 1, 2 ou 3: "
set CORRECAO_REDE=
if "%op%"=="1" set CORRECAO_REDE=tudo
if "%op%"=="2" set CORRECAO_REDE=local
if "%op%"=="3" set CORRECAO_REDE=teste
if "%CORRECAO_REDE%"=="" goto menu
echo.
echo Iniciando... (Ctrl+C para parar; depois volta a este menu para trocar a rede)
echo.
node server.js
echo.
echo Servidor parado.
pause
goto menu
