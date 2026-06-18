@echo off
REM ============================================================
REM  Claude DeepSeek V4 - Windows Installer Launcher
REM  Usage: double-click install.bat or run from cmd/PowerShell
REM  Author: Tahribat.com / @Liarhack
REM ============================================================

setlocal

REM Try python, then py launcher
where python >nul 2>nul
if %ERRORLEVEL%==0 (
    python "%~dp0setup.py" %*
    goto :end
)

where py >nul 2>nul
if %ERRORLEVEL%==0 (
    py "%~dp0setup.py" %*
    goto :end
)

echo [HATA] Python bulunamadi.
echo.
echo Python'u su adresten yukleyebilirsiniz: https://www.python.org/downloads/
echo Kurulum sirasinda "Add Python to PATH" secenegini isaretlediginizden emin olun.
echo.
pause
exit /b 1

:end
pause
endlocal