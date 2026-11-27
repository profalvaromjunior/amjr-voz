@echo off
chcp 65001 >nul
title AMJR Voz
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
  echo.
  echo  O AMJR Voz precisa do Python, que ainda nao esta instalado.
  echo.
  choice /C SN /M " Quer que eu instale o Python agora pelo winget"
  if errorlevel 2 (
    echo.
    echo  Instale em https://www.python.org/downloads/ e marque "Add python.exe to PATH".
    echo.
    pause
    exit /b
  )
  winget install -e --id Python.Python.3.12 --scope user
  echo.
  echo  Python instalado. Feche esta janela e abra o "Abrir AMJR Voz.bat" de novo.
  echo.
  pause
  exit /b
)

python -c "import edge_tts" 2>nul || (
  echo Instalando o motor de voz edge-tts ^(so na primeira vez^)...
  python -m pip install --upgrade edge-tts
)

start "" pythonw "%~dp0amjr_voz.py"
