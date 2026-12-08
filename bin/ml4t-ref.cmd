@echo off
rem Windows shim for bin/ml4t-ref, which is a bash script.
setlocal

for %%I in ("%~dp0..") do set "ROOT=%%~fI"
set "BASH="
for /f "usebackq delims=" %%B in (`call "%~dp0_bash-path.cmd"`) do set "BASH=%%B"
if not defined BASH exit /b 127

"%BASH%" "%ROOT%\bin\ml4t-ref" %*
exit /b %ERRORLEVEL%
