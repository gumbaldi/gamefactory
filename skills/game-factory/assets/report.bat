@echo off
setlocal EnableExtensions DisableDelayedExpansion
rem A project opened from a WSL share can use the distribution's Python.
for /f "tokens=1,2,* delims=\" %%A in ("%~dp0.") do (
    set "distro=%%B"
    set "folder=/%%C"
    if /i "%%A"=="wsl.localhost" goto wsl
    if /i "%%A"=="wsl$" goto wsl
)
:native
where py.exe >nul 2>nul
if errorlevel 1 (
    python.exe -I -B "%~dp0report.py" --no-open
) else (
    py.exe -3 -I -B "%~dp0report.py" --no-open
)
goto done
:wsl
rem CMD may have warned about the UNC working directory before starting us.
if "%~1"=="" if /i "%CD%"=="%SystemRoot%" cls
rem Some wsl.exe versions treat quotes around the distro name as literal.
rem Only pass a simple name unquoted. Windows Python also accepts UNC paths.
set "safe=abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789._-"
for /f "eol=\ delims=%safe%" %%N in ("%distro%") do goto native
rem A root default would leave a private report unreadable by the project owner.
set "account="
set "owner="
for /f "delims=" %%N in ('wsl.exe -d %distro% --exec stat -Lc %%U /proc/self "%folder:\=/%"') do (
    if defined account (set "owner=%%N") else (set "account=%%N")
)
if "%account%"=="root" set "account=%owner%"
if not defined account goto native
for /f "eol=\ delims=%safe%" %%N in ("%account%") do goto native
wsl.exe -d %distro% -u %account% --exec python3 -I -B "%folder:\=/%/report.py" --no-open
if not "%errorlevel%"=="0" goto native
:done
if not "%errorlevel%"=="0" goto failed
if /i "%~1"=="--no-open" exit /b 0
start "" "%~dp0report-current.html"
if not errorlevel 1 exit /b 0
:failed
if "%~1"=="" pause
exit /b 1
