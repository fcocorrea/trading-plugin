@echo off
rem Windows shim for bin/trading-engine, which is a bash script. It resolves the
rem repository root from its own location, so copying bin/ is not enough: keep it
rem next to the launcher it runs.
setlocal

for %%I in ("%~dp0..") do set "ROOT=%%~fI"
set "BASH="
for /f "usebackq delims=" %%B in (`call "%~dp0_bash-path.cmd"`) do set "BASH=%%B"
if not defined BASH exit /b 127

"%BASH%" "%ROOT%\bin\trading-engine" %*
exit /b %ERRORLEVEL%
