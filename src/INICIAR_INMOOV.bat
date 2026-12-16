@echo off
cd /d "%~dp0"
title InMoov Vetex - Robotics and Vision Platform (Build 3.5)
cls
echo ======================================================================
echo           INMOOV VETEX - ROBOTICS AND COMPUTER VISION PLATFORM
echo ======================================================================
echo.
echo [1/3] Verificando ambiente virtual Python (.venv)...

".venv\Scripts\python.exe" -c "import sys" >nul 2>&1
if not errorlevel 1 goto VENV_OK

echo [AVISO] Ajustando ou criando ambiente Python (.venv) para este computador...
powershell -NoProfile -Command "$py = (Get-Command python -ErrorAction SilentlyContinue).Source; if (-not $py) { $py = (Get-ChildItem $env:LOCALAPPDATA\Programs\Python\Python3*\python.exe -ErrorAction SilentlyContinue | Select-Object -Last 1).FullName }; if ($py -and (Test-Path '.venv\pyvenv.cfg')) { $dir = Split-Path $py -Parent; (Get-Content '.venv\pyvenv.cfg') -replace '^home\s*=.*$', ('home = ' + $dir) -replace '^executable\s*=.*$', ('executable = ' + $py) -replace '^command\s*=.*$', ('command = ' + $py + ' -m venv ' + $PWD.Path + '\.venv') | Set-Content '.venv\pyvenv.cfg' -Encoding ASCII }"

".venv\Scripts\python.exe" -c "import sys" >nul 2>&1
if not errorlevel 1 goto VENV_OK

echo [INFO] Criando novo ambiente virtual .venv...
python -m venv .venv
if errorlevel 1 goto ERRO_PYTHON
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\pip.exe" install -r requirements.txt
goto VENV_OK

:ERRO_PYTHON
echo.
echo [ERRO] Python nao encontrado neste computador!
echo Instale o Python 3.10 ou 3.11 marcando a opcao "Add Python to PATH".
pause
exit /b 1

:VENV_OK
echo Liberando porta 8000 e encerrando instancias anteriores...
powershell -NoProfile -Command "Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique | Where-Object { $_ -gt 0 } | ForEach-Object { Stop-Process -Id $_ -Force -ErrorAction SilentlyContinue }; Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*uvicorn*server:app*' -or $_.CommandLine -like '*python*server.py*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }" >nul 2>&1
timeout /t 1 /nobreak >nul

echo [2/3] Iniciando Servidor FastAPI e Motor de Visao Computacional...
echo       - Mao Robotica: MediaPipe Hands 3D (COM8)
echo       - Monitor de Conexao e Sobrecarga Mecanica Ativo (Build 3.5)
echo.

start "InMoov Server (FastAPI / Vision)" ".venv\Scripts\python.exe" -m uvicorn server:app --host 0.0.0.0 --port 8000

echo Aguardando o servidor ficar online em http://127.0.0.1:8000 ...
powershell -NoProfile -Command "for ($i=0; $i -lt 25; $i++) { try { $r = Invoke-WebRequest -Uri 'http://127.0.0.1:8000/api/status' -UseBasicParsing -TimeoutSec 1 -ErrorAction Stop; if ($r.StatusCode -eq 200) { break } } catch {}; Start-Sleep -Milliseconds 500 }"

echo [3/3] Abrindo Interface Web no Navegador...
start "" "http://127.0.0.1:8000/?v=3.5&t=%RANDOM%"

echo.
echo ======================================================================
echo   [OK] SISTEMA INMOOV VETEX INICIADO EM: http://127.0.0.1:8000
echo   Para encerrar, clique no botao Encerrar na interface ou feche a janela.
echo ======================================================================
echo.
timeout /t 4 >nul
