@echo off
setlocal
set "COMMUNITYLAB_STORAGE_BACKEND=local"
cd /d "%~dp0"
set "PYTHON=%~dp0.venv\Scripts\python.exe"
if not exist "%PYTHON%" set "PYTHON=%~dp0..\CommunityLab-revisao-76\.venv\Scripts\python.exe"
if not exist "%PYTHON%" (
  echo Ambiente Python nao encontrado.
  pause
  exit /b 1
)
"%PYTHON%" -c "from pathlib import Path; import os,sys; k=next((l.split('=',1)[1].strip().strip(chr(34)).strip(chr(39)) for l in Path('.env').read_text(encoding='utf-8-sig').splitlines() if l.strip().startswith('COHERE_API_KEY=')), ''); assert k and k!='sua_chave_cohere_aqui', 'Configure COHERE_API_KEY no .env'; os.environ['COHERE_API_KEY']=k; os.environ['COHERE_MODEL']='command-r-plus-08-2024'; os.environ['LLM_MAX_OUTPUT_TOKENS']='4096'; os.environ['LLM_TIMEOUT_SECONDS']='180'; sys.argv=['streamlit','run','app/main.py','--server.port','8502','--server.address','127.0.0.1']; from streamlit.web.cli import main; main()"
if errorlevel 1 pause
