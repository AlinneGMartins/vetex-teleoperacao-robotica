@echo off
title Encerrar InMoov
cls
echo Encerrando servidor e liberando camera do InMoov...
powershell -Command "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*uvicorn server:app*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
echo.
echo [OK] Processos do InMoov encerrados com sucesso.
timeout /t 2 /nobreak >nul
