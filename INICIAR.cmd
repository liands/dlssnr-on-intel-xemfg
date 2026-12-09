@echo off
setlocal
cd /d "%~dp0"
if not exist "%~dp0nr-0.0.8\python\python.exe" (
  echo Pacote incompleto. Baixe o ZIP Windows x64 em Releases e extraia tudo.
  pause
  exit /b 1
)
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -STA -ExecutionPolicy Bypass -File "%~dp0nr-0.0.8\windows-wizard.ps1"
if errorlevel 1 (
  echo Nao foi possivel iniciar. Consulte README.md e mantenha esta mensagem.
  pause
  exit /b 1
)
exit /b 0
