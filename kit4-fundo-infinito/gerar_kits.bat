@echo off
chcp 65001 >nul
python "%~dp0gerar_kits_cli.py" %*
echo.
pause
