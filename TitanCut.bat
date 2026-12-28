@echo off
chcp 65001 >nul
title TitanCut - by TitanKatya19
cd /d "%~dp0"
if exist ".venv\listo" goto abrir

set "PY="
for %%V in (3.13 3.12 3.11) do if not defined PY (py -%%V -c "import sys" >nul 2>nul && set "PY=py -%%V")
if not defined PY (python -c "import sys;sys.exit(not (3,11)<=sys.version_info[:2]<=(3,13))" >nul 2>nul && set "PY=python")
if not defined PY (
  echo.
  echo  Falta Python 3.11, 3.12 o 3.13. Es gratis.
  echo  Abre PowerShell, pega esto y vuelve a abrir TitanCut:
  echo.
  echo     winget install Python.Python.3.12
  echo.
  pause
  exit /b 1
)
echo.
echo  Primera vez: instalando lo necesario. Solo pasa una vez.
echo.
%PY% -m venv .venv || goto fallo
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt || goto fallo
echo ok>".venv\listo"

:abrir
".venv\Scripts\python.exe" app.py %*
if errorlevel 1 pause
exit /b

:fallo
echo.
echo  No se ha podido instalar. Revisa tu conexion y vuelve a intentarlo.
pause
exit /b 1
