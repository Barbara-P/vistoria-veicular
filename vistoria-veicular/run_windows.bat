@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Ambiente .venv nao encontrado. Siga os passos de instalacao do README.md.
  pause
  exit /b 1
)
call ".venv\Scripts\activate.bat"
python -m streamlit run app/assistente.py
