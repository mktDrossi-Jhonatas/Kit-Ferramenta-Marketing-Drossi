node server.js
for /l %%i in (1,1,30) do (
  ping -n 2 127.0.0.1 >nul
  call :ligado
  if not errorlevel 1 goto abrir
)
echo O servidor nao respondeu. Veja a janela "Correcao de Fotos Antigas" na barra de tarefas.
pause
exit /b 1
:abrir
exit /b 0
:ligado
netstat -ano -p tcp | findstr /r /c:":3700 .*LISTENING" >nul
exit /b %errorlevel%
